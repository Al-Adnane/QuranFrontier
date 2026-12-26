"""
Time Dilation
=============
Special and general relativistic time dilation computations.

Implements:
- Special relativistic time dilation (Lorentz factor)
- General relativistic gravitational time dilation (Schwarzschild)
- Twin paradox with acceleration phases
- Gravitational redshift / blueshift
- GPS satellite time correction (combined SR + GR)
"""

import numpy as np
from typing import Dict, Optional, Tuple

# Physical constants (SI)
C = 299_792_458.0          # speed of light (m/s)
G = 6.674_30e-11           # gravitational constant (m³ kg⁻¹ s⁻²)
M_EARTH = 5.972e24         # Earth mass (kg)
R_EARTH = 6.371e6          # Earth radius (m)
M_SUN = 1.989e30           # Solar mass (kg)


class TimeDilation:
    """Relativistic time dilation calculations.

    Covers both special relativity (velocity-based) and general relativity
    (gravitational) time dilation effects.
    """

    def __init__(self, c: float = C, G_const: float = G):
        """Initialize with physical constants.

        Args:
            c: Speed of light (m/s).
            G_const: Gravitational constant.
        """
        self.c = c
        self.G = G_const

    # ------------------------------------------------------------------ #
    #  Special Relativity                                                 #
    # ------------------------------------------------------------------ #

    def lorentz_factor(self, v: float) -> float:
        """Lorentz factor γ = 1/√(1 - v²/c²).

        Args:
            v: Velocity (m/s). Must be < c.

        Returns:
            Lorentz factor γ >= 1.
        """
        beta = v / self.c
        if abs(beta) >= 1.0:
            raise ValueError(f"Velocity {v} m/s exceeds speed of light.")
        return 1.0 / np.sqrt(1.0 - beta**2)

    def sr_time_dilation(self, proper_time: float, v: float) -> float:
        """Time elapsed in stationary frame given proper time at velocity v.

        Δt = γ Δτ  (moving clock runs slow).

        Args:
            proper_time: Proper time interval (s).
            v: Velocity (m/s).

        Returns:
            Coordinate time in stationary frame.
        """
        gamma = self.lorentz_factor(v)
        return proper_time * gamma

    def sr_proper_time(self, coordinate_time: float, v: float) -> float:
        """Proper time experienced by traveler at velocity v.

        Δτ = Δt / γ

        Args:
            coordinate_time: Time in stationary frame (s).
            v: Velocity (m/s).

        Returns:
            Proper time experienced by moving observer.
        """
        gamma = self.lorentz_factor(v)
        return coordinate_time / gamma

    # ------------------------------------------------------------------ #
    #  General Relativity                                                 #
    # ------------------------------------------------------------------ #

    def schwarzschild_radius(self, M: float) -> float:
        """Schwarzschild radius r_s = 2GM/c².

        Args:
            M: Mass (kg).

        Returns:
            Schwarzschild radius (m).
        """
        return 2.0 * self.G * M / self.c**2

    def gr_time_dilation_factor(self, M: float, r: float) -> float:
        """Gravitational time dilation factor at radius r from mass M.

        √(1 - r_s/r) where r_s = 2GM/c².

        Clock at r runs slow by this factor relative to infinity.

        Args:
            M: Central mass (kg).
            r: Radial distance from center (m). Must be > r_s.

        Returns:
            Time dilation factor (0, 1]. 1 = no dilation (infinity).
        """
        r_s = self.schwarzschild_radius(M)
        if r <= r_s:
            raise ValueError(f"r={r} m is at or below Schwarzschild radius {r_s} m.")
        return np.sqrt(1.0 - r_s / r)

    def gr_time_ratio(self, M: float, r1: float, r2: float) -> float:
        """Ratio of clock rates at two radii: dt1/dt2.

        A clock at r1 ticks this many times for each tick at r2.

        Args:
            M: Central mass.
            r1: First radius.
            r2: Second radius.

        Returns:
            Clock rate ratio.
        """
        f1 = self.gr_time_dilation_factor(M, r1)
        f2 = self.gr_time_dilation_factor(M, r2)
        return f1 / f2

    # ------------------------------------------------------------------ #
    #  Gravitational redshift                                             #
    # ------------------------------------------------------------------ #

    def gravitational_redshift(
        self, freq_emit: float, M: float, r_emit: float, r_obs: float
    ) -> Dict:
        """Gravitational redshift between two radii.

        f_obs / f_emit = √(1 - r_s/r_emit) / √(1 - r_s/r_obs)

        Args:
            freq_emit: Emitted frequency (Hz).
            M: Central mass (kg).
            r_emit: Emission radius (m).
            r_obs: Observer radius (m).

        Returns:
            Dict with observed frequency, wavelength ratio, z.
        """
        ratio = self.gr_time_dilation_factor(M, r_emit) / self.gr_time_dilation_factor(M, r_obs)
        freq_obs = freq_emit * ratio
        z = (freq_emit - freq_obs) / freq_obs  # redshift parameter
        return {
            "freq_emitted_Hz": freq_emit,
            "freq_observed_Hz": freq_obs,
            "frequency_ratio": ratio,
            "redshift_z": z,
            "is_redshifted": r_emit < r_obs,  # light climbing out of gravity well
        }

    # ------------------------------------------------------------------ #
    #  Twin paradox                                                       #
    # ------------------------------------------------------------------ #

    def twin_paradox(
        self,
        v_cruise: float,
        distance: float,
        acceleration: float = 0.0,
    ) -> Dict:
        """Compute twin paradox aging difference.

        Simple model: instantaneous turnaround (acceleration=0) or
        constant acceleration phases at start/end.

        Args:
            v_cruise: Cruise velocity (m/s).
            distance: One-way distance (m).
            acceleration: Acceleration for ramp-up phases (m/s²). 0 = instant.

        Returns:
            Dict with Earth time, traveler time, age difference.
        """
        gamma = self.lorentz_factor(v_cruise)

        if acceleration > 0:
            # Time to accelerate to v_cruise
            t_accel = v_cruise / acceleration
            # Distance during acceleration: d = v²/(2a)
            d_accel = v_cruise**2 / (2.0 * acceleration)

            if 2 * d_accel > distance:
                # Never reaches cruise speed; use pure acceleration profile
                # d = (1/2) a t², so t = sqrt(2d/a) for each half
                t_half = np.sqrt(2.0 * distance / acceleration)
                earth_time_oneway = 2 * t_half
                # Proper time under constant acceleration:
                # τ = (c/a) sinh(a t_coord / c)  ... approximate for v << c
                # Use SR integral: dτ = dt√(1-(at/c)²)
                n_steps = 10000
                dt_step = t_half / n_steps
                proper_oneway = 0.0
                for phase in range(2):  # accel + decel
                    for i in range(n_steps):
                        t_i = i * dt_step
                        v_i = acceleration * t_i if phase == 0 else v_cruise - acceleration * t_i
                        v_i = min(abs(v_i), 0.9999 * self.c)
                        proper_oneway += dt_step * np.sqrt(1 - (v_i / self.c) ** 2)
            else:
                d_cruise = distance - 2 * d_accel
                t_cruise = d_cruise / v_cruise
                earth_time_oneway = 2 * t_accel + t_cruise

                # Proper time: acceleration phases + cruise
                n_steps = 5000
                proper_accel = 0.0
                dt_a = t_accel / n_steps
                for i in range(n_steps):
                    v_i = acceleration * i * dt_a
                    v_i = min(v_i, 0.9999 * self.c)
                    proper_accel += dt_a * np.sqrt(1 - (v_i / self.c) ** 2)
                proper_cruise = t_cruise / gamma
                proper_oneway = 2 * proper_accel + proper_cruise

            earth_time = 2 * earth_time_oneway
            traveler_time = 2 * proper_oneway
        else:
            # Instantaneous turnaround
            earth_time_oneway = distance / v_cruise
            earth_time = 2 * earth_time_oneway
            traveler_time = earth_time / gamma

        return {
            "v_cruise_m_s": v_cruise,
            "v_cruise_fraction_c": v_cruise / self.c,
            "lorentz_factor": gamma,
            "distance_m": distance,
            "earth_time_s": earth_time,
            "traveler_time_s": traveler_time,
            "age_difference_s": earth_time - traveler_time,
            "earth_time_years": earth_time / (365.25 * 86400),
            "traveler_time_years": traveler_time / (365.25 * 86400),
        }

    # ------------------------------------------------------------------ #
    #  GPS correction                                                     #
    # ------------------------------------------------------------------ #

    def gps_time_correction(
        self,
        orbit_altitude: float = 20_200_000.0,
        orbit_speed: float = 3_874.0,
    ) -> Dict:
        """Combined SR + GR time correction for GPS satellites.

        SR effect: satellite clock runs slow (velocity).
        GR effect: satellite clock runs fast (weaker gravity).

        Args:
            orbit_altitude: Altitude above Earth surface (m).
            orbit_speed: Orbital speed (m/s).

        Returns:
            Dict with SR, GR, and net corrections in ns/day.
        """
        r_sat = R_EARTH + orbit_altitude
        seconds_per_day = 86400.0

        # SR: slower by factor 1/γ
        gamma = self.lorentz_factor(orbit_speed)
        sr_rate = 1.0 / gamma  # satellite clock rate vs ground
        sr_drift_per_day = (sr_rate - 1.0) * seconds_per_day  # negative = runs slow

        # GR: satellite at weaker gravity runs faster
        factor_surface = self.gr_time_dilation_factor(M_EARTH, R_EARTH)
        factor_orbit = self.gr_time_dilation_factor(M_EARTH, r_sat)
        gr_rate = factor_orbit / factor_surface  # > 1 means satellite runs faster
        gr_drift_per_day = (gr_rate - 1.0) * seconds_per_day

        net_drift = sr_drift_per_day + gr_drift_per_day

        return {
            "orbit_altitude_m": orbit_altitude,
            "orbit_speed_m_s": orbit_speed,
            "sr_drift_ns_per_day": sr_drift_per_day * 1e9,
            "gr_drift_ns_per_day": gr_drift_per_day * 1e9,
            "net_drift_ns_per_day": net_drift * 1e9,
            "net_effect": "satellite runs fast" if net_drift > 0 else "satellite runs slow",
        }

    # ------------------------------------------------------------------ #
    #  Main compute interface                                             #
    # ------------------------------------------------------------------ #

    def compute(
        self,
        v: float = 0.8 * C,
        proper_time: float = 1.0,
        M: float = M_SUN,
        r: float = 1e6,
        distance: float = 4.0 * 9.461e15,  # 4 light-years
    ) -> Dict:
        """Run comprehensive time dilation analysis.

        Args:
            v: Velocity for SR computations (m/s).
            proper_time: Proper time interval (s).
            M: Mass for GR computations (kg).
            r: Radius for GR computations (m).
            distance: Travel distance for twin paradox (m).

        Returns:
            Full results dict.
        """
        gamma = self.lorentz_factor(v)
        coord_time = self.sr_time_dilation(proper_time, v)

        gr_factor = self.gr_time_dilation_factor(M, r)
        r_s = self.schwarzschild_radius(M)

        twin = self.twin_paradox(v, distance)
        gps = self.gps_time_correction()

        redshift = self.gravitational_redshift(
            freq_emit=1e14, M=M_EARTH, r_emit=R_EARTH, r_obs=R_EARTH + 400_000
        )

        return {
            "special_relativity": {
                "velocity_m_s": v,
                "velocity_fraction_c": v / self.c,
                "lorentz_factor": gamma,
                "proper_time_s": proper_time,
                "coordinate_time_s": coord_time,
                "time_dilation_ratio": gamma,
            },
            "general_relativity": {
                "mass_kg": M,
                "radius_m": r,
                "schwarzschild_radius_m": r_s,
                "gr_dilation_factor": gr_factor,
                "clock_runs_at_fraction": gr_factor,
            },
            "twin_paradox": twin,
            "gps_correction": gps,
            "gravitational_redshift": redshift,
        }
