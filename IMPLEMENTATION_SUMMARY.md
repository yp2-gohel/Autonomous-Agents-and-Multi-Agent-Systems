# Implementation and verification report

Implemented directly in the existing project on 16 December 2026. No commits or remote pushes were made. Original coursework instructions and supplied assertions were preserved. No worksheet HTML question files were present in the initial project inventory. The open-task files supplied no approved topic, additional constraints or tutor feedback.

## Completion table

| Activity | Implementation Status | Execution Status | Test Status | Output Location |
|---|---|---|---|---|
| WS1 A1 Conway | Completed | Completed, headless and original GIF program | Passed | 1-ws1/ca/results; 1-ws1/ca/simulation.gif |
| WS1 A2 HighLife | Completed | Completed | Passed | 1-ws1/ca/results |
| WS1 A3 comparison | Completed | Completed | CA tests passed | 1-ws1/ca/results |
| WS1 A4 bridge workflow | Completed | Mock completed; real execution Blocked | Passed with mocks | 1-ws1/llm/results |
| WS2 A1 A* | Completed | Completed, headless and original visualisation | Passed | 2-ws2/ge/results; visualisations |
| WS2 A2 Q-learning | Completed | Completed, 5000 training episodes | Passed | 2-ws2/ge/results |
| WS2 A3 comparison | Completed | Completed, 100 paired evaluation episodes | Navigation tests passed | 2-ws2/ge/results |
| Open warehouse | Completed as proposed design | Completed, 30 experiments and configured main | Passed; tutor approval Pending | 3-open/results |

## Environment

Detected Python 3.12.6. The supplied PyCharm project used inherited SDK configuration and did not name a concrete interpreter. Created `.venv` with system site packages after sandboxed ensurepip failed; the approved retry succeeded. Installation using `.venv/Scripts/python.exe -m pip install -r requirements.txt` succeeded. Select this interpreter in PyCharm. The initial broad dependency resolution failed; compatible LangChain core, LangSmith and Google API package constraints were added. Dependencies were installed in the available Python before the virtual environment was created. This environment inherits existing system packages; a clean isolated virtual environment is preferable for deployment.

## Implementation decisions

CA retains the framework neighbourhood and boundary handling. Synchronous double buffering implements Conway and HighLife. YAML chooses the rule; the graphical program no longer cycles through unrelated registered rules. The supplied maximum-iteration convention checks truncation before the next attempted step.

A* follows the exact coursework reward-derived step cost, Manhattan/Euclidean heuristics, heap search, path tracking and replanning. Negative goal costs in the supplied YAML invalidate general textbook A* optimality guarantees. Q-learning uses float32 tables, masked actions and targets, terminal reward-only updates, bounded epsilon decay, snapshots and shape-checked restoration. Empty next-action masks bootstrap zero. Slip events and executed/intended actions are recorded by the existing environment. Learning is disabled during evaluation.

Bridge uses Pydantic output schemas and LangGraph state, feedback routing, parallel perspective specialists and synthesis. Screening fails explicitly after three unsuccessful attempts. API credentials remain in the environment and are never overwritten from YAML. No real findings were generated. The mock output is labelled synthetic; it tests workflow mechanics. The oracle import alias fixes supplied tests that used two module paths for the same module. UTF-8 and sorted document loading improve reproducibility.

Warehouse uses a central nearest-pickup allocator and autonomous robot state machines. A* replans around occupied cells. Sequential reservations prevent shared cells and swaps; rotating priority and random backoff mitigate stalls. It is a separate module because the supplied framework grid state supports one robot. It does not guarantee deadlock freedom, allocation optimality or real-world robot safety. Pickup and delivery take no separate service time.

## Actual experiments

CA: 30?30, seed 42, density 0.3, Moore radius 1, dead boundaries, 100 steps. Both start with 274 live cells. Conway finishes at 28 and HighLife at 116. Neither final transition is a fixed point. See summary.csv for measured timing and populations.csv for changed cells and per-step population changes. One initial configuration cannot establish general rule superiority or all oscillator periods.

Navigation: 5000 training episodes, seed 42, alpha 0.1, gamma 0.99, epsilon 1.0 with decay 0.99995 per transition and floor 0.01. The original grid, goals, 100-step cap and slip probabilities were preserved. Each agent used seeds 0?99 for evaluation. Both succeeded in 100/100 episodes. A* averaged 24.32 steps, reward 82.961, path length 22.8, 1.52 failed movements, 4.15 sampled slips and 4.14 replans. Q-learning averaged 25.60 steps, reward 87.989, path length 24.62, 0.98 failed movements and 3.31 sampled slips. A sampled slip may execute the originally requested action. Different trajectories consume different random draws even with paired seeds. See analysis.md for training time and comparison.csv for measured evaluation time. Timings are machine-specific.

Warehouse: robot counts 1/3/5, task counts 8/16, seeds 0?4, 12?10 grid, six shelf obstacles and 1000-step cap. Mean completion rates are 1.000, 0.99375 and 0.975. Incomplete runs are retained. Configured default main completed all 12 tasks in 45 ticks with 122 movements, mean delivery time 10.5 ticks, utilisation 0.9333 and no collisions.

## Reproduction commands

From the root:

```powershell
python tools/experiments.py cellular
python tools/experiments.py navigation
python tools/experiments.py warehouse
python 3-open/src/main.py
python tools/verify.py
```

Original entry points: `python src/ca_main.py` in `1-ws1/ca`; `python src/ge_main.py` and `python src/rl_training.py` in `2-ws2/ge`; `python src/bridge_condition_wf_main.py` in `1-ws1/llm`. The reproducible headless training command above saves the evaluation model used by ge_main. The original training script retains its graphical plot functions and pickle output.

## Testing

Independent subprocess suites avoid collisions between the supplied overlapping `src` package names. `tools/verify.py` runs `python -m pytest -v -p no:cacheprovider` in each activity directory and saves exact output to results/pytest.txt. Cache writing is disabled because this managed Windows workspace denied pytest cache permissions. The serialization test writes an actual NPZ under results because pytest temporary directories with restrictive permissions were inaccessible in this environment. No supplied tests were deleted, skipped or weakened. The nine supplied navigation skips remain unchanged.

Final verification: CA 57 passed; LLM 25 passed; navigation 38 passed and 9 original skips; warehouse 3 passed. Total: 123 passed, 9 original skips, no failing executable tests. Results are recorded in test_results.json and the individual pytest.txt files. Compile checks passed for all activity source files.

## Remaining blockers and manual steps

- Set GOOGLE_API_KEY in the local process environment for real Gemini execution. The `.env.example` file is documentation and is not automatically loaded. Real workflow output will save to llm/results/real_execution.json. No real recommendation is claimed.
- Tutor topic approval, feedback, checkpoint discussion and signatures remain pending. No tutor statements were invented.
- Controlled experiments cover the listed configurations, not all possible rules, environments or warehouse layouts. Warehouse congestion leaves some tasks incomplete; this is measured behaviour, not hidden failure.
- The complete original graphical navigation run generated trajectory GIFs and summary PNGs. Interactive desktop responsiveness was not manually inspected.
- No oral assessment, tutor checkpoint or academic approval can be performed automatically.

## Modified files

- `README.md`
- `requirements.txt`
- `1-ws1/ca/src/ca_main.py`
- `1-ws1/ca/src/algos/conway.py`
- `1-ws1/ca/src/envs/cellular_env.py`
- `1-ws1/ca/config/cellular_env.yaml`
- `1-ws1/ca/tests/test_conway_rule.py`
- `1-ws1/llm/src/bridge_condition_wf_main.py`
- `1-ws1/llm/src/oracle_wf_main.py`
- `1-ws1/llm/src/wf_utils.py`
- `2-ws2/ge/src/algos/a_star_core.py`
- `2-ws2/ge/src/algos/q_learning_core.py`
- `2-ws2/ge/src/envs/grid_env.py`
- `2-ws2/ge/src/rl_training.py`
- `2-ws2/ge/src/ge_main.py`
- `3-open/open-task.md`
- `3-open/design-feedback.md`
- `1-ws1/a1-TODO.md`
- `1-ws1/a2-TODO.md`
- `1-ws1/a3-TODO.md`
- `1-ws1/a4-TODO.md`
- `2-ws2/a1-TODO.md`
- `2-ws2/a2-TODO.md`
- `2-ws2/a3-TODO.md`

## Created source and support files

- `.gitignore`
- `.env.example`
- `tools/experiments.py`
- `tools/verify.py`
- `1-ws1/ca/src/algos/highlife.py`
- `1-ws1/ca/tests/test_highlife.py`
- `1-ws1/llm/tests/test_workflow_execution.py`
- `2-ws2/ge/tests/test_edge_cases.py`
- `3-open/src/warehouse.py`
- `3-open/src/main.py`
- `3-open/config/warehouse.yaml`
- `3-open/tests/test_warehouse.py`
- `3-open/README.md`
- `test_results.json`
- `IMPLEMENTATION_SUMMARY.md`

## Generated artifacts

- `1-ws1/ca/results/Conway_B3_S23.png`
- `1-ws1/ca/results/HighLife_B36_S23.png`
- `1-ws1/ca/results/analysis.md`
- `1-ws1/ca/results/final_population.png`
- `1-ws1/ca/results/population.png`
- `1-ws1/ca/results/populations.csv`
- `1-ws1/ca/results/pytest.txt`
- `1-ws1/ca/results/summary.csv`
- `1-ws1/llm/results/mock_execution.json`
- `1-ws1/llm/results/pytest.txt`
- `1-ws1/llm/results/workflow.png`
- `2-ws2/ge/results/analysis.md`
- `2-ws2/ge/results/comparison.csv`
- `2-ws2/ge/results/comparison_reward.png`
- `2-ws2/ge/results/comparison_seconds.png`
- `2-ws2/ge/results/comparison_steps.png`
- `2-ws2/ge/results/comparison_success.png`
- `2-ws2/ge/results/epsilon.png`
- `2-ws2/ge/results/evaluation.csv`
- `2-ws2/ge/results/moving_average.png`
- `2-ws2/ge/results/pytest.txt`
- `2-ws2/ge/results/q_policy.npz`
- `2-ws2/ge/results/reward.png`
- `2-ws2/ge/results/steps.png`
- `2-ws2/ge/results/success.png`
- `2-ws2/ge/results/training.csv`
- `2-ws2/ge/visualisations/a_star_summary.png`
- `2-ws2/ge/visualisations/a_star_trajectory.gif`
- `2-ws2/ge/visualisations/combined_agent_statistics.png`
- `2-ws2/ge/visualisations/q-learning_summary.png`
- `2-ws2/ge/visualisations/q-learning_trajectory.gif`
- `3-open/results/analysis.md`
- `3-open/results/average_delivery_time.png`
- `3-open/results/collisions.png`
- `3-open/results/completed_tasks.png`
- `3-open/results/completion.png`
- `3-open/results/experiments.csv`
- `3-open/results/movements.png`
- `3-open/results/pytest.txt`
- `3-open/results/seconds.png`
- `3-open/results/snapshot.png`
- `3-open/results/utilisation.png`

Additional created configuration: `pytest.ini` in each of `1-ws1/ca`, `1-ws1/llm`, `2-ws2/ge` and `3-open`, restricting discovery to the original tests directories.
