import pytest

from cse516_mas.auction import generate_random_matrix, parse_matrix_lines, solve_assignment


def test_solve_assignment_finds_maximum_value_matching():
    matrix = (
        (9, 2, 7),
        (6, 4, 3),
        (5, 8, 1),
    )

    result = solve_assignment(matrix)

    assert result.assignment == (2, 0, 1)
    assert result.objective_value == 21
    assert result.pairs() == ((0, 2), (1, 0), (2, 1))


def test_parse_matrix_lines_accepts_homework_format():
    matrix = parse_matrix_lines(
        [
            "C = [[1, 2, 3],",
            "     [4, 5, 6],",
            "     [7, 8, 9]]",
        ]
    )

    assert matrix == ((1, 2, 3), (4, 5, 6), (7, 8, 9))


def test_generate_random_matrix_is_reproducible():
    first = generate_random_matrix(size=2, max_value=10, seed=516)
    second = generate_random_matrix(size=2, max_value=10, seed=516)

    assert first == second
    assert len(first) == 2
    assert all(len(row) == 2 for row in first)


def test_solve_assignment_rejects_non_square_matrix():
    with pytest.raises(ValueError, match="square"):
        solve_assignment([[1, 2, 3], [4, 5, 6]])


def test_generate_random_matrix_rejects_invalid_arguments():
    with pytest.raises(ValueError, match="positive"):
        generate_random_matrix(size=0, max_value=10)

    with pytest.raises(ValueError, match="non-negative"):
        generate_random_matrix(size=2, max_value=-1)
