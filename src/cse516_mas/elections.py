"""Voting-rule tabulation helpers for the candidate homework."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass
from pathlib import Path

NUMBER_RE = re.compile(r"\d+")


@dataclass(frozen=True)
class Ballot:
    """A compressed ballot: ``count`` voters sharing the same ranking."""

    count: int
    ranking: tuple[int, ...]


@dataclass(frozen=True)
class Election:
    """Parsed election data."""

    candidates: tuple[str, ...]
    ballots: tuple[Ballot, ...]


@dataclass(frozen=True)
class ElectionResult:
    """Scores and instant-runoff outcome for an election."""

    plurality: tuple[int, ...]
    borda: tuple[int, ...]
    approval: tuple[int, ...]
    elimination_order: tuple[int, ...]
    runoff_rounds: tuple[tuple[int, ...], ...]
    winner: int


def parse_election_lines(lines: Iterable[str]) -> Election:
    """Parse the candidate-count, candidate-name, and ballot rows."""

    iterator = iter(lines)
    candidate_count = None
    for line in iterator:
        stripped = line.strip()
        if stripped.isdigit():
            candidate_count = int(stripped)
            break

    if candidate_count is None or candidate_count <= 0:
        raise ValueError("election input must start with a positive candidate count")

    candidates: list[str | None] = [None] * candidate_count
    for _ in range(candidate_count):
        raw_line = next(iterator, "")
        candidate_match = re.match(r"^(\d+)\s*,\s*(.+?)\s*$", raw_line.strip())
        if not candidate_match:
            continue

        candidate_id = int(candidate_match.group(1))
        if 1 <= candidate_id <= candidate_count:
            candidates[candidate_id - 1] = candidate_match.group(2)

    ballots: list[Ballot] = []
    for raw_line in iterator:
        line = raw_line.strip()
        if not line:
            continue

        numbers = [int(value) for value in NUMBER_RE.findall(line)]
        if len(numbers) < 2:
            continue

        voter_count, ranking = numbers[0], tuple(numbers[1:])
        if voter_count <= 0:
            continue
        if all(1 <= candidate <= candidate_count for candidate in ranking):
            ballots.append(Ballot(voter_count, ranking))

    named_candidates = tuple(
        name if name is not None else f"Candidate {index + 1}"
        for index, name in enumerate(candidates)
    )
    return Election(candidates=named_candidates, ballots=tuple(ballots))


def parse_election_file(path: str | Path) -> Election:
    """Read an election from ``path``."""

    with Path(path).open(encoding="utf-8") as input_file:
        return parse_election_lines(input_file)


def tabulate_election(election: Election) -> ElectionResult:
    """Compute plurality, Borda, approval, and instant-runoff results."""

    candidate_count = len(election.candidates)
    plurality = [0] * candidate_count
    borda = [0] * candidate_count
    approval = [0] * candidate_count

    for ballot in election.ballots:
        if not ballot.ranking:
            continue

        plurality[ballot.ranking[0] - 1] += ballot.count
        for rank, candidate in enumerate(ballot.ranking):
            borda[candidate - 1] += (candidate_count - rank - 1) * ballot.count
            approval[candidate - 1] += ballot.count

    eliminated = [False] * candidate_count
    elimination_order: list[int] = []
    runoff_rounds: list[tuple[int, ...]] = []

    while len(elimination_order) < candidate_count - 1:
        runoff = [0] * candidate_count
        for ballot in election.ballots:
            for candidate in ballot.ranking:
                index = candidate - 1
                if not eliminated[index]:
                    runoff[index] += ballot.count
                    break

        runoff_rounds.append(tuple(runoff))
        loser = min(
            (index for index in range(candidate_count) if not eliminated[index]),
            key=lambda index: (runoff[index], index),
        )
        eliminated[loser] = True
        elimination_order.append(loser)

    winner = next(index for index, is_eliminated in enumerate(eliminated) if not is_eliminated)
    return ElectionResult(
        plurality=tuple(plurality),
        borda=tuple(borda),
        approval=tuple(approval),
        elimination_order=tuple(elimination_order),
        runoff_rounds=tuple(runoff_rounds),
        winner=winner,
    )
