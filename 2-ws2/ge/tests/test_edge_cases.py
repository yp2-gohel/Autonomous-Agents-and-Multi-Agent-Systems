from pathlib import Path
from unittest.mock import Mock
import numpy as np
import pytest
from src.algos.q_learning_core import QLearningAgent
from src.algos.a_star_core import AStarAgent


def test_empty_next_mask_finite_update():
    agent = QLearningAgent(2, 4)
    agent.update(0, 0, 2, 1, False, np.zeros(4, dtype=bool))
    assert np.isclose(agent.q_table[0, 0], .2)


def test_terminal_no_bootstrap_and_file_roundtrip():
    agent = QLearningAgent(2, 4)
    agent.q_table[1] = 100
    agent.update(0, 0, 2, 1, True)
    assert np.isclose(agent.q_table[0, 0], .2)
    target = Path(__file__).resolve().parents[1] / 'results/test_roundtrip.npz'
    np.savez(target, **agent.get_state())
    restored = QLearningAgent(2, 4)
    with np.load(target) as saved:
        restored.set_state(dict(saved))
    assert np.array_equal(restored.q_table, agent.q_table)


def test_invalid_parameters():
    with pytest.raises(ValueError):
        QLearningAgent(0, 4)
    with pytest.raises(ValueError):
        QLearningAgent(2, 4, learning_rate=2)


def test_astar_replans_after_deviation():
    env = Mock()
    env.goal_positions = [(2, 0)]
    env.ACTION_DELTAS = [(0,-1), (1,0), (0,1), (-1,0)]
    agent = AStarAgent(env)
    agent._find_path = Mock(side_effect=[[(0,0),(1,0),(2,0)], [(0,1),(1,1),(2,1),(2,0)]])
    assert agent.get_action((0,0)) == 1
    assert agent.get_action((0,1)) == 1
    assert agent._find_path.call_count == 2
