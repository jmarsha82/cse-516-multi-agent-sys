"""Assignment-problem helpers for the auction-algorithm homework.

The original homework script demonstrates Bertsekas-style auction matching.
This module exposes the same problem as deterministic, unit-testable functions:
given a square value matrix, assign each agent to exactly one object so the
total value is maximized.
"""

from __future__ import annotations

import random
import re
from collections.abc import Iterable, Sequence
from dataclasses import dataclass
from pathlib import Path

NUMBER_RE = re.compile(r"-?\d+")


@dataclass(frozen=True)
class AssignmentResult:
    """Optimal one-to-one assignment for a square value matrix."""

    assignment: tuple[int, ...]
    objective_value: int

    def pairs(self) -> tuple[tuple[int, int], ...]:
        """Return ``(agent, object)`` pairs for display and assertions."""

        return tuple(enumerate(self.assignment))


def validate_square_matrix(matrix: Sequence[Sequence[int]]) -> tuple[tuple[int, ...], ...]:
    """Validate and freeze a non-empty square integer matrix."""

    if not matrix:
        raise ValueError("matrix must contain at least one row")

    size = len(matrix)
    frozen = tuple(tuple(int(value) for value in row) for row in matrix)
    bad_rows = [index for index, row in enumerate(frozen) if len(row) != size]
    if bad_rows:
        raise ValueError(f"matrix must be square; invalid row indexes: {bad_rows}")

    return frozen


def parse_matrix_lines(lines: Iterable[str]) -> tuple[tuple[int, ...], ...]:
    """Parse a square integer matrix from assignment-style text.

    The homework example stores a Python-looking matrix with brackets and
    commas. This parser intentionally reads the numbers from each row so it can
    also handle simpler whitespace-separated input.
    """

    rows = []
    for line in lines:
        values = [int(value) for value in NUMBER_RE.findall(line)]
        if values:
            rows.append(values)
    return validate_square_matrix(rows)


def parse_matrix_file(path: str | Path) -> tuple[tuple[int, ...], ...]:
    """Read a value matrix from ``path``."""

    with Path(path).open(encoding="utf-8") as input_file:
        return parse_matrix_lines(input_file)


def generate_random_matrix(
    size: int,
    max_value: int,
    seed: int | None = None,
) -> tuple[tuple[int, ...], ...]:
    """Generate a reproducible square value matrix."""

    if size <= 0:
        raise ValueError("size must be positive")
    if max_value < 0:
        raise ValueError("max_value must be non-negative")

    # Assignment simulations need reproducibility, not cryptographic randomness.
    generator = random.Random(seed)  # nosec B311
    return tuple(
        tuple(generator.randint(0, max_value) for _ in range(size))
        for _ in range(size)
    )


def solve_assignment(matrix: Sequence[Sequence[int]]) -> AssignmentResult:
    """Solve the maximum-weight bipartite assignment problem.

    A dynamic-programming solver is used instead of an external linear
    programming package so tests and CI do not require PuLP. The state is the
    set of already-chosen objects; each step assigns the next agent.
    """

    values = validate_square_matrix(matrix)
    size = len(values)
    best: dict[int, tuple[int, tuple[int, ...]]] = {0: (0, ())}

    for agent in range(size):
        next_best: dict[int, tuple[int, tuple[int, ...]]] = {}
        for mask, (score, assignment) in best.items():
            for obj in range(size):
                bit = 1 << obj
                if mask & bit:
                    continue

                new_mask = mask | bit
                candidate = (score + values[agent][obj], assignment + (obj,))
                current = next_best.get(new_mask)
                if current is None or candidate[0] > current[0]:
                    next_best[new_mask] = candidate
        best = next_best

    objective_value, assignment = best[(1 << size) - 1]
    return AssignmentResult(assignment=assignment, objective_value=objective_value)
