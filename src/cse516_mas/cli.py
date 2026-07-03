"""Command-line interface for the CSE516 assignment utilities."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from .auction import parse_matrix_file, solve_assignment
from .elections import parse_election_file, tabulate_election


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="cse516-mas",
        description="Run CSE516 multi-agent systems assignment utilities.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    auction = subparsers.add_parser("auction", help="solve a maximum-value assignment matrix")
    auction.add_argument(
        "matrix_file",
        type=Path,
        help="text file containing a square value matrix",
    )

    election = subparsers.add_parser("election", help="tabulate candidate election data")
    election.add_argument(
        "election_file",
        type=Path,
        help="text file containing candidate and ballot data",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "auction":
        matrix = parse_matrix_file(args.matrix_file)
        result = solve_assignment(matrix)
        payload = {
            "objective_value": result.objective_value,
            "assignment": [{"agent": agent, "object": obj} for agent, obj in result.pairs()],
        }
    else:
        election = parse_election_file(args.election_file)
        result = tabulate_election(election)
        payload = {
            "winner": {
                "candidate_number": result.winner + 1,
                "name": election.candidates[result.winner],
            },
            "plurality": result.plurality,
            "borda": result.borda,
            "approval": result.approval,
            "elimination_order": [index + 1 for index in result.elimination_order],
        }

    print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
