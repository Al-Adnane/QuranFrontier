"""
Liquid Network (Liquid Time-Constant Neural ODE)
=================================================
Implements liquid time-constant networks where the time constant tau
adapts based on input, enabling the network to handle irregular timing.

Core equation:
    dx/dt = -x/tau(x, I) + f(x, I)

where:
    tau(x, I) = tau_base + sigmoid(W_tau @ [x, I])
    f(x, I) = tanh(W_f @ [x, I] + b_f)

Uses scipy.integrate.solve_ivp for ODE solving.
"""

import numpy as np
from scipy.integrate import solve_ivp
from typing import Dict, List, Optional, Tuple, Callable


def _sigmoid(x: np.ndarray) -> np.ndarray:
    """Numerically stable sigmoid."""
    return np.where(x >= 0, 1 / (1 + np.exp(-x)), np.exp(x) / (1 + np.exp(x)))


def _tanh(x: np.ndarray) -> np.ndarray:
    """Hyperbolic tangent."""
    return np.tanh(x)


class LiquidNetwork:
    """Liquid Time-Constant Neural ODE Network.

    A continuous-time recurrent network where the time constant adapts
    to the input signal, allowing natural handling of irregularly-sampled
    time series data.
    """

    def __init__(
        self,
        input_dim: int = 4,
        hidden_dim: int = 8,
        output_dim: int = 2,
        tau_base: float = 1.0,
        seed: int = 42,
    ):
        """Initialize the liquid network.

        Args:
            input_dim: Dimension of input signal.
            hidden_dim: Dimension of hidden (liquid) state.
            output_dim: Dimension of output.
            tau_base: Base time constant.
            seed: Random seed for weight initialization.
        """
        self.input_dim = input_dim
        self.hidden_dim = hidden_dim
        self.output_dim = output_dim
        self.tau_base = tau_base

        rng = np.random.default_rng(seed)
        scale = 0.1

        # Weights for time constant adaptation
        self.W_tau = rng.normal(0, scale, (hidden_dim, hidden_dim + input_dim))
        self.b_tau = rng.normal(0, scale, hidden_dim)

        # Weights for dynamics f(x, I)
        self.W_f = rng.normal(0, scale, (hidden_dim, hidden_dim + input_dim))
        self.b_f = rng.normal(0, scale, hidden_dim)

        # Output projection
        self.W_out = rng.normal(0, scale, (output_dim, hidden_dim))
        self.b_out = np.zeros(output_dim)

    def _tau(self, x: np.ndarray, I: np.ndarray) -> np.ndarray:
        """Compute adaptive time constant.

        tau(x, I) = tau_base + softplus(W_tau @ [x, I] + b_tau)

        Softplus ensures tau > tau_base > 0.

        Args:
            x: Hidden state (hidden_dim,).
            I: Input signal (input_dim,).

        Returns:
            Time constants (hidden_dim,).
        """
        xI = np.concatenate([x, I])
        pre = self.W_tau @ xI + self.b_tau
        # softplus: log(1 + exp(x))
        softplus = np.log1p(np.exp(np.clip(pre, -20, 20)))
        return self.tau_base + softplus

    def _f(self, x: np.ndarray, I: np.ndarray) -> np.ndarray:
        """Compute nonlinear dynamics term.

        f(x, I) = tanh(W_f @ [x, I] + b_f)

        Args:
            x: Hidden state.
            I: Input signal.

        Returns:
            Dynamics contribution (hidden_dim,).
        """
        xI = np.concatenate([x, I])
        return _tanh(self.W_f @ xI + self.b_f)

    def dynamics(self, t: float, x: np.ndarray, input_fn: Callable) -> np.ndarray:
        """ODE right-hand side: dx/dt = -x/tau(x,I) + f(x,I).

        Args:
            t: Current time.
            x: Hidden state.
            input_fn: Function mapping time -> input vector.

        Returns:
            Time derivative of state.
        """
        I = input_fn(t)
        tau = self._tau(x, I)
        f = self._f(x, I)
        return -x / tau + f

    def readout(self, x: np.ndarray) -> np.ndarray:
        """Linear readout from hidden state.

        Args:
            x: Hidden state.

        Returns:
            Output vector.
        """
        return self.W_out @ x + self.b_out

    def forward(
        self,
        input_fn: Callable,
        t_span: Tuple[float, float],
        x0: Optional[np.ndarray] = None,
        t_eval: Optional[np.ndarray] = None,
        method: str = "RK45",
    ) -> Dict:
        """Integrate the liquid network ODE forward in time.

        Args:
            input_fn: Function t -> input vector (input_dim,).
            t_span: (t_start, t_end).
            x0: Initial hidden state. None = zeros.
            t_eval: Times at which to store the solution.
            method: ODE solver method.

        Returns:
            Dict with times, hidden states, outputs, and tau values.
        """
        if x0 is None:
            x0 = np.zeros(self.hidden_dim)

        sol = solve_ivp(
            fun=lambda t, x: self.dynamics(t, x, input_fn),
            t_span=t_span,
            y0=x0,
            method=method,
            t_eval=t_eval,
            max_step=0.1,
            rtol=1e-6,
            atol=1e-8,
        )

        # Compute outputs and tau at each time point
        outputs = []
        tau_values = []
        for i in range(len(sol.t)):
            x = sol.y[:, i]
            outputs.append(self.readout(x))
            I = input_fn(sol.t[i])
            tau_values.append(self._tau(x, I).tolist())

        return {
            "times": sol.t.tolist(),
            "hidden_states": sol.y.T.tolist(),
            "outputs": [o.tolist() for o in outputs],
            "tau_values": tau_values,
            "n_timesteps": len(sol.t),
            "solver_success": sol.success,
            "solver_message": sol.message,
        }

    def process_sequence(
        self,
        inputs: np.ndarray,
        timestamps: np.ndarray,
    ) -> Dict:
        """Process a discrete sequence with irregular timestamps.

        Constructs a piecewise-constant input function and integrates.

        Args:
            inputs: Input array of shape (T, input_dim).
            timestamps: Corresponding timestamps of shape (T,).

        Returns:
            Dict with outputs at each timestamp.
        """
        T = len(timestamps)

        def input_fn(t: float) -> np.ndarray:
            # Find the most recent input
            idx = np.searchsorted(timestamps, t, side="right") - 1
            idx = max(0, min(idx, T - 1))
            return inputs[idx]

        t_span = (timestamps[0], timestamps[-1])
        return self.forward(input_fn, t_span, t_eval=timestamps)

    def compute(
        self,
        n_timesteps: int = 100,
        t_max: float = 10.0,
        signal_type: str = "sinusoidal",
        seed: int = 42,
    ) -> Dict:
        """Run a demonstration of the liquid network.

        Args:
            n_timesteps: Number of evaluation points.
            t_max: Maximum time.
            signal_type: Input signal type ('sinusoidal', 'step', 'noise').
            seed: Random seed for noise signal.

        Returns:
            Comprehensive results dict.
        """
        rng = np.random.default_rng(seed)
        t_eval = np.linspace(0, t_max, n_timesteps)

        # Define input signal
        if signal_type == "sinusoidal":
            def input_fn(t):
                freqs = np.array([0.5, 1.0, 1.5, 2.0])[:self.input_dim]
                return np.sin(2 * np.pi * freqs * t)
        elif signal_type == "step":
            def input_fn(t):
                signal = np.zeros(self.input_dim)
                signal[0] = 1.0 if t > t_max / 3 else 0.0
                signal[min(1, self.input_dim - 1)] = 1.0 if t > 2 * t_max / 3 else 0.0
                return signal
        elif signal_type == "noise":
            noise_data = rng.normal(0, 1, (n_timesteps, self.input_dim))
            def input_fn(t):
                idx = int(t / t_max * (n_timesteps - 1))
                idx = max(0, min(idx, n_timesteps - 1))
                return noise_data[idx]
        else:
            raise ValueError(f"Unknown signal type: {signal_type}")

        # Run forward pass
        result = self.forward(input_fn, (0, t_max), t_eval=t_eval)

        # Compute summary statistics
        hidden_arr = np.array(result["hidden_states"])
        output_arr = np.array(result["outputs"])
        tau_arr = np.array(result["tau_values"])

        result.update({
            "config": {
                "input_dim": self.input_dim,
                "hidden_dim": self.hidden_dim,
                "output_dim": self.output_dim,
                "tau_base": self.tau_base,
                "signal_type": signal_type,
            },
            "statistics": {
                "hidden_mean": float(np.mean(hidden_arr)),
                "hidden_std": float(np.std(hidden_arr)),
                "hidden_max": float(np.max(np.abs(hidden_arr))),
                "output_mean": float(np.mean(output_arr)),
                "output_std": float(np.std(output_arr)),
                "tau_mean": float(np.mean(tau_arr)),
                "tau_std": float(np.std(tau_arr)),
                "tau_min": float(np.min(tau_arr)),
                "tau_max": float(np.max(tau_arr)),
            },
        })

        return result
