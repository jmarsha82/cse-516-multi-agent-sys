# CSE516 Multi-Agent Systems

This repository contains coursework artifacts for **CSE516: Multi-Agent Systems** at
Washington University in St. Louis. The original files look like homework and final-project
submissions from a class, with Python scripts, assignment PDFs, sample input data, and a final
writeup.

The repo now also includes a small tested Python package that makes the executable assignment code
easier to run, test, and maintain.

## Repository contents

| Path | Purpose |
| --- | --- |
| `hw1/HW1.pdf` | Homework 1 prompt or submission document. |
| `hw1/auction.py` | Original auction/matching assignment script. It parses a value matrix, solves an assignment problem with an auction-style algorithm, and contains an optional PuLP linear-programming comparison. |
| `hw1/example1.txt` | Example value matrix for the homework 1 assignment problem. |
| `hw2/HW2.pdf` | Homework 2 prompt or submission document. No executable code is present for this homework. |
| `hw3/HW3.pdf` | Homework 3 prompt or submission document. |
| `hw3/candidate.py` | Original voting-rule assignment script. It reads ranked candidate data and computes plurality, Borda, approval, and instant-runoff outputs. |
| `hw3/ED-00016-00000001.txt` | Election/candidate dataset used by the homework 3 script. |
| `project/Final Project Writeup.pdf` | Final project writeup artifact. |
| `src/cse516_mas/` | Testable Python package derived from the executable homework concepts. |
| `tests/` | Unit tests for the package and command-line interface. |
| `.github/workflows/ci.yml` | GitHub Actions pipeline for unit tests, coverage, quality scanning, security scanning, and dependency review. |

## What the code does

### Homework 1: assignment and auction matching

The homework 1 code is about a classic multi-agent resource allocation problem: given a square
matrix of values, assign each agent to exactly one object and each object to exactly one agent so
the total value is as large as possible.

The original script in `hw1/auction.py` includes:

- Parsing for a square value matrix stored in a text file.
- Random matrix generation for repeated trials.
- An auction-style iterative matching solver.
- A PuLP-based integer linear programming solver for comparison.
- Console output for objective value, iteration count, agent count, and timing.

The testable package version in `src/cse516_mas/auction.py` keeps the same assignment-problem
purpose but removes the runtime dependency on PuLP. It uses deterministic dynamic programming to
find the optimal maximum-value one-to-one matching. This makes the result straightforward to unit
test and reliable in CI.

### Homework 3: election and voting rules

The homework 3 code analyzes ranked candidate ballots. The original `candidate.py` script computes
several social-choice outcomes over compressed ballots where each row begins with the number of
voters who submitted that ranking.

The package version in `src/cse516_mas/elections.py` provides testable parsing and tabulation for:

- **Plurality voting**: only the first ranked candidate receives the ballot count.
- **Borda count**: candidates receive points based on ranking position.
- **Approval voting**: every listed candidate receives the ballot count.
- **Instant-runoff voting**: the lowest current first-choice candidate is eliminated each round,
  and ballots transfer to the next non-eliminated candidate.

## Command-line interface

The repo now has a small CLI named `cse516-mas`.

Install the package locally:

```bash
python -m pip install -e .
```

Solve the homework 1 assignment matrix:

```bash
cse516-mas auction hw1/example1.txt
```

Tabulate the homework 3 election dataset:

```bash
cse516-mas election hw3/ED-00016-00000001.txt
```

You can also run the CLI directly from the checkout by putting `src` on `PYTHONPATH`.

PowerShell:

```powershell
$env:PYTHONPATH = "src"
python -m cse516_mas.cli auction hw1/example1.txt
python -m cse516_mas.cli election hw3/ED-00016-00000001.txt
```

Bash:

```bash
PYTHONPATH=src python -m cse516_mas.cli auction hw1/example1.txt
PYTHONPATH=src python -m cse516_mas.cli election hw3/ED-00016-00000001.txt
```

After `python -m pip install -e .`, this also works:

```bash
python -m cse516_mas.cli auction hw1/example1.txt
python -m cse516_mas.cli election hw3/ED-00016-00000001.txt
```

## Unit tests

Tests are written with `pytest` and coverage is measured with `coverage.py`.

Run the test suite:

```bash
python -m pytest
```

Run tests with coverage, matching the GitHub Actions pipeline:

```bash
python -m coverage run -m pytest
python -m coverage report
```

Coverage is configured in `pyproject.toml` with a minimum line coverage threshold of 90%.

## GitHub Actions pipeline

The CI pipeline is defined in `.github/workflows/ci.yml` and runs on every push and pull request.

### Unit Tests

The `Unit Tests` job:

- Checks out the repository.
- Sets up Python 3.12.
- Installs the package in editable mode with `pytest` and `coverage`.
- Runs `python -m coverage run -m pytest`.
- Runs `python -m coverage report`, which enforces the configured 90% threshold.

### Code Scanning

The pipeline keeps code scanning in separate quality and security jobs.

#### Quality

The `Code Scanning / Quality` job runs Ruff, a fast Python linter, using GitHub annotation output.
This catches common correctness, import-order, modernization, and style issues in the maintained
package and tests. The historical homework scripts are preserved as submitted class artifacts and
are not part of the lint target.

#### Security

The `Code Scanning / Security` job uses free GitHub and Python ecosystem security tooling:

- **CodeQL** for semantic Python security analysis.
- **Bandit** for Python security linting, with SARIF upload into GitHub code scanning.
- **pip-audit** for known vulnerabilities in declared Python runtime dependencies when
  `requirements.txt` contains real dependency entries. This project currently has no runtime
  third-party dependencies, so the workflow prints a skip message for that step.

### Dependency Review

The `Dependency Review` job runs on pull requests and uses GitHub's dependency review action to
flag risky dependency changes before they are merged.

## Development notes

- The original homework scripts are intentionally kept in `hw1/` and `hw3/` as class artifacts.
- New code lives under `src/cse516_mas/` so it can be imported and tested cleanly.
- The package avoids external runtime dependencies. CI installs only test, lint, and scanning tools.
- The assignment solver and election tabulator raise explicit exceptions for invalid structured
  input instead of exiting the process, which makes them easier to test and reuse.
