import pytest

from cse516_mas.elections import parse_election_lines, tabulate_election


def test_tabulate_election_computes_scores_and_runoff_winner():
    election = parse_election_lines(
        [
            "3",
            "1,Ada",
            "2,Ben",
            "3,Cy",
            "4,1,2,3",
            "3,2,1,3",
            "2,3,1,2",
        ]
    )

    result = tabulate_election(election)

    assert election.candidates == ("Ada", "Ben", "Cy")
    assert result.plurality == (4, 3, 2)
    assert result.borda == (13, 10, 4)
    assert result.approval == (9, 9, 9)
    assert result.elimination_order == (2, 1)
    assert result.winner == 0


def test_parser_skips_invalid_ballots_and_fills_missing_candidate_names():
    election = parse_election_lines(
        [
            "2",
            "1,Ada",
            "5,1,3",
            "2,2,1",
            "0,1,2",
        ]
    )

    result = tabulate_election(election)

    assert election.candidates == ("Ada", "Candidate 2")
    assert len(election.ballots) == 1
    assert result.plurality == (0, 2)
    assert result.winner == 1


def test_parser_rejects_missing_candidate_count():
    with pytest.raises(ValueError, match="candidate count"):
        parse_election_lines(["Ada", "1,Ada"])


def test_parser_ignores_blank_lines_and_non_positive_ballots():
    election = parse_election_lines(["1", "", "1,Ada", "", "0,1", "2,1"])

    result = tabulate_election(election)

    assert len(election.ballots) == 1
    assert result.plurality == (2,)
    assert result.winner == 0
