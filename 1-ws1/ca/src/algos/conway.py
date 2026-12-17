import numpy as np
from aamaslib.ca.algos import UpdateRule


# ==== CLASSIC CELLULAR AUTOMATON RULES ====

class ConwayRule(UpdateRule):
    """Classic Conway's Game of Life rules (B3/S23)."""

    def __init__(self):
        self.survival_rules = {2, 3}
        self.birth_rules = {3}
    def __call__(self, grid: np.ndarray, row: int, col: int, neighbours: int) -> int:
        if grid[row, col] == 1:
            return 1 if neighbours in self.survival_rules else 0
        else:
            return 1 if neighbours in self.birth_rules else 0
    @property
    def name(self) -> str:
        return "Conway_B3_S23"
