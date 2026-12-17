# Warehouse simulation

Run `python 3-open/src/main.py` from the portfolio root. Configuration is in
`config/warehouse.yaml`. Run experiments with `python tools/experiments.py warehouse`
and tests with `python -m pytest 3-open/tests -v`.

Robots independently navigate to assigned pickups and deliveries. A central task
allocator assigns the nearest unassigned pickup. A* treats other robots as
temporary obstacles. Sequential cell reservations prevent shared occupancy and
head-on swaps. Priority rotates every tick; random backoff follows three stalled
ticks. This is a discrete sequential movement model, not a continuous robot model.
It does not guarantee deadlock freedom or optimal allocation. The framework's
single-agent environment is not extended because its state model cannot represent
multiple robot occupancies; the open simulation is a separate Python module.

Actual experiments and measured limitations are in `results/analysis.md` and
`results/experiments.csv`. Tutor approval and checkpoint assessment remain pending.
