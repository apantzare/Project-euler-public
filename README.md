# Project Euler (Python): Problems 0-99

Python solutions for Project Euler problems 0-99, organized into folders of ten problems each (00-09, 10-19, ..., 90-99). Every problem lives in its own Jupyter notebook. Project Euler problems are © Project Euler; this repo only contains my source code.

## Structure

```
.
├── 00-09/
│   ├── problem 0.ipynb
│   ├── problem 1.ipynb
│   └── ...
├── 10-19/
│   ├── problem 10.ipynb
│   └── ...
...
└── 90-99/
    ├── problem 90.ipynb
    └── problem 99.ipynb
```

## How to Run

1. Create the environment (Python 3.15, dependencies pinned in `pyproject.toml`):

```
uv sync
```

2. Launch the notebook server from the repo root:

```
.venv/bin/jupyter notebook
```

3. Open any problem notebook and execute the cells.

Notebooks are self-contained: every solution is inlined in its own cells, with no
shared helper modules. Almost all of them are pure standard library; a couple use
numpy where a vectorized inner loop is what keeps them fast.

## Execution time

Every notebook runs end-to-end in under **1 second** from a cold kernel.

![Cold execution time per notebook](euler_execution_times.png)

`euler_notebook_timings.csv` holds the measurements and `euler_execution_times.png`
is generated from it. To refresh both after changing a notebook:

```
.venv/bin/python tools/time_notebooks.py "problem 50-59/problem 51.ipynb"   # re-time specific notebooks
.venv/bin/python tools/time_notebooks.py                                    # or re-time all 100
.venv/bin/python tools/plot_times.py                                        # redraw the chart
```

Each notebook is timed in its own freshly started kernel, and the runs are
sequential on purpose, since running them in parallel inflates the numbers
through CPU contention.

## Notes

- Solutions favour the mathematical shortcut over brute force: closed forms, sieves, digit-multiset enumeration, Markov chains, and bitmask search where it pays off.
- Each notebook opens with a markdown cell stating the problem and the approach actually implemented.
- Supporting reasoning, derivations, and occasional alternative approaches are embedded directly in the notebooks.

## Progress

- Problems 0-99 solved and organized by tens.
