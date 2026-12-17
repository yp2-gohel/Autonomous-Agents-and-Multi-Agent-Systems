# Autonomous Agents & Multi Agent Systems Worksheets 2026

## Implemented software and reproducible runs

Use Python 3.12. Install with `python -m pip install -r requirements.txt`.
For isolation, create `python -m venv .venv` and select `.venv/Scripts/python.exe`
in PyCharm. Activate it in PowerShell with `.venv/Scripts/Activate.ps1`.
The university package index is required for AAMASLib.

Run from the root:

```powershell
python tools/experiments.py cellular
python tools/experiments.py navigation
python tools/experiments.py warehouse
python 3-open/src/main.py
```

These commands produce actual CSV data, PNG plots and analysis in
`1-ws1/ca/results`, `2-ws2/ge/results` and `3-open/results`. Navigation trains
5000 episodes with seed 42, saves `q_policy.npz`, then evaluates both agents
on 100 paired seeds with Q-learning exploration and updates disabled. Training
time is reported separately. CA compares identical initial states for 100 steps
with dead boundaries. The warehouse comparison uses 30 configurations and seeds.

For the original graphical activities, run `python src/ca_main.py` from
`1-ws1/ca`, or `python src/ge_main.py` from `2-ws2/ge`. Select either
`Conway_B3_S23` or `HighLife_B36_S23` using `rule_key` in the CA YAML.

Set `$env:GOOGLE_API_KEY='your-key'` in your local PowerShell session and run
`python src/bridge_condition_wf_main.py` from `1-ws1/llm`. The example `.env`
file is documentation; Python does not automatically load it. The workflow
screens reports, checks extraction, classifies by perspective, invokes specialist
assessments and synthesises a timeframe. Screening is limited to three attempts.
Mock tests do not establish real inspection conclusions. The workflow diagram is
in `1-ws1/llm/results/workflow.png`.

Run `python -m pytest -v` separately from `1-ws1/ca`, `1-ws1/llm` and
`2-ws2/ge`; their supplied tests use overlapping `src` package names. Warehouse
tests run from the root with `python -m pytest 3-open/tests -v`.
Original skipped tests remain unchanged. See `IMPLEMENTATION_SUMMARY.md` for
verified statuses, measured results and outstanding limitations.

1. Install the libraries in `requirements.txt` that you need to complete the worksheets. The documentation for ``aamaslib`` is available on the [ammaslib website](https://uwe-csai.github.io/aamas-resources.github.io/index.html)

2. *Read* and *understand* the code snippets provided. There is rich documentation throughout the code.

3. Once you understand them follow the instructions given in the TODO files, in some cases you just need to *copy* and *paste* the code provided in the corresponding files in the `src` folder of the corresponding worksheet.

4. Then you can try to run the code. 

5. Commit and push the resulting source code to your unique aamas github repository. 

6. Check the deadline for submission of the worksheets and make sure you complete the checkpoint timely. You can complete checkpoints separately, first worksheet 1, and later worksheet 2, as long as you do it before worksheets due date.

---

This worksheet enables you to explore and practice key concepts in artificial agent-based systems. This split in two parts:

## Worksheet 1 

### Cellular Automata 

  * [CA Introduction](1-ws1/ca-intro.md)
  * [Activity 1](1-ws1/a1-TODO.md)
  * [Activity 2](1-ws1/a2-TODO.md)
  * [Activity 3](1-ws1/a3-TODO.md)

### LLM-based Agents

  * [LLM MAS Introduction](1-ws1/llm_mas_intro.md)
  * [Activity 1](1-ws1/a4-TODO.md)


## Worksheet 2

### Reinforcement Learning & Search-based Navigation

  * [Introduction](2-ws2/ge-intro.md)
  * [Activity 1](2-ws2/a1-TODO.md)
  * [Activity 2](2-ws2/a2-TODO.md)
  * [Activity 3](2-ws2/a3-TODO.md)



