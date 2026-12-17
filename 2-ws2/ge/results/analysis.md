Training: 5000 episodes, seed 42, alpha 0.1, gamma 0.99, epsilon 1.0, decay 0.99995 per transition, floor 0.01. Training seconds: 6.0335. Evaluation: 100 paired seeds, unchanged supplied grid and slip probabilities; no Q updates or exploration.

[
  {
    "algorithm": "A*",
    "success": 1.0,
    "steps": 24.32,
    "reward": 82.961,
    "seconds": 0.0013805549999233336,
    "path_length": 22.8,
    "failed_movements": 1.52,
    "slips": 4.15,
    "replans": 4.14
  },
  {
    "algorithm": "Q-learning",
    "success": 1.0,
    "steps": 25.6,
    "reward": 87.98899999999999,
    "seconds": 0.000485388997476548,
    "path_length": 24.62,
    "failed_movements": 0.98,
    "slips": 3.31,
    "replans": 0.0
  }
]

A* uses the supplied reward-derived costs, including negative goal costs; textbook optimality guarantees therefore do not apply. Q-learning depends on training coverage. Failed movements count unchanged positions, not all slips. Timing includes action computation and environment stepping.