import sys
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from warehouse import Warehouse


def test_deliveries_and_collisions():
    env = Warehouse(robots=3, tasks=8)
    result = env.run()
    assert result['completed_tasks'] == 8
    assert all(len(set(frame)) == 3 for frame in env.history)


def test_obstacles():
    env = Warehouse(obstacles=[(1, 1)])
    assert (1, 1) not in env.path((0, 1), (2, 1), set())


def test_invalid():
    with pytest.raises(ValueError):
        Warehouse(width=0)
