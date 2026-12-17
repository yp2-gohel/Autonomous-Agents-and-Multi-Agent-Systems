import numpy as np
from aamaslib.ca.envs import BaseCellularEnvironment
from typing import Tuple, Dict


class CellularEnvironment(BaseCellularEnvironment):
    """
    A concrete implementation of the base class.
    Implements the step logic by applying the update rule 
    to every cell in the grid for one iteration.
    """

    def step(self) -> Tuple[np.ndarray, bool, bool, Dict]:
        truncated = self.iteration >= self.max_iterations
        if truncated:
            return self.grid.copy(), False, truncated, {"reason": "max_iterations"}

        new_grid = np.zeros_like(self.grid)
        for i in range(self.height):
            for j in range(self.width):
                neighbours = self._count_neighbours(i, j)
                new_grid[i, j] = self.update_rule(self.grid, i, j, neighbours)
        self.grid = new_grid
        self.iteration += 1
        terminated = self._is_terminated()
        return self.grid.copy(), terminated, truncated, self.get_state()
