import numpy as np
import pytest
from src.algos.highlife import HighLifeRule
from src.envs.cellular_env import CellularEnvironment


@pytest.mark.parametrize('alive', [0, 1])
@pytest.mark.parametrize('neighbours', range(9))
def test_highlife_truth_table(alive, neighbours):
    grid = np.array([[alive]])
    assert HighLifeRule()(grid, 0, 0, neighbours) == int(neighbours in ({2, 3} if alive else {3, 6}))


def test_synchronous_blinker_and_limit():
    env = CellularEnvironment({'grid': ['.....', '..O..', '..O..', '..O..', '.....'], 'max_iterations': 2}, update_rule=HighLifeRule())
    initial = env.reset()[0] if isinstance(env.reset(), tuple) else env.grid.copy()
    env.step()
    assert env.grid[2].tolist() == [0, 1, 1, 1, 0]
    env.step()
    assert np.array_equal(initial, env.grid)
    assert env.step()[2]
