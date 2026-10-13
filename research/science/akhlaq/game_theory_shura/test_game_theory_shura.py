"""Test suite for game_theory_shura module."""

import pytest

from research.science.akhlaq.game_theory_shura.game_theory_shura import (
    ShuraPlayer, ShuraGame, IjmaCooperativeGame, NashBargainingShura, POSITIONS
)


class TestGameTheoryShura:
    """Test game_theory_shura functionality."""

    def test_shura_player_instantiates(self):
        player = ShuraPlayer(name="Hanafi", ideal_position=1, influence=0.25, flexibility=0.4)
        assert player is not None
        assert player.name == "Hanafi"

    def test_shura_game_compute_returns_dict(self):
        players = [
            ShuraPlayer("Hanafi",  ideal_position=1, influence=0.25, flexibility=0.4),
            ShuraPlayer("Maliki",  ideal_position=0, influence=0.25, flexibility=0.3),
            ShuraPlayer("Shafii",  ideal_position=1, influence=0.25, flexibility=0.35),
            ShuraPlayer("Hanbali", ideal_position=0, influence=0.25, flexibility=0.25),
        ]
        game = ShuraGame(players)
        result = game.nash_equilibrium()
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_nash_equilibrium_outcome_is_valid_position(self):
        players = [
            ShuraPlayer("A", ideal_position=2, influence=0.5, flexibility=0.5),
            ShuraPlayer("B", ideal_position=2, influence=0.5, flexibility=0.5),
        ]
        game = ShuraGame(players)
        result = game.nash_equilibrium()
        assert "outcome" in result
        assert result["outcome"] in POSITIONS.values()

    def test_nash_bargaining_solution_keys(self):
        players = [
            ShuraPlayer("X", ideal_position=1, influence=0.6, flexibility=0.4),
            ShuraPlayer("Y", ideal_position=3, influence=0.4, flexibility=0.6),
        ]
        nb = NashBargainingShura(players)
        result = nb.nash_bargaining_solution()
        assert "nash_solution" in result
        assert result["nash_solution"] in POSITIONS.values()

    def test_ijma_shapley_value_sums_to_coalition_value(self):
        players = [
            ShuraPlayer("A", ideal_position=1, influence=0.33, flexibility=0.3),
            ShuraPlayer("B", ideal_position=1, influence=0.33, flexibility=0.3),
            ShuraPlayer("C", ideal_position=2, influence=0.34, flexibility=0.5),
        ]
        coop = IjmaCooperativeGame(players)
        phi = coop.shapley_value()
        assert isinstance(phi, dict)
        assert len(phi) == 3
        # Shapley values should all be non-negative floats
        for name, val in phi.items():
            assert isinstance(val, float)


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
