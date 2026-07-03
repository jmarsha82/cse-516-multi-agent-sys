import json

from cse516_mas.cli import main


def test_cli_auction_outputs_json(tmp_path, capsys):
    matrix_file = tmp_path / "matrix.txt"
    matrix_file.write_text("1 9\n8 2\n", encoding="utf-8")

    assert main(["auction", str(matrix_file)]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["objective_value"] == 17
    assert payload["assignment"] == [
        {"agent": 0, "object": 1},
        {"agent": 1, "object": 0},
    ]


def test_cli_election_outputs_json(tmp_path, capsys):
    election_file = tmp_path / "election.txt"
    election_file.write_text("2\n1,Ada\n2,Ben\n3,1,2\n2,2,1\n", encoding="utf-8")

    assert main(["election", str(election_file)]) == 0

    payload = json.loads(capsys.readouterr().out)
    assert payload["winner"] == {"candidate_number": 1, "name": "Ada"}
    assert payload["plurality"] == [3, 2]
