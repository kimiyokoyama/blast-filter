from unittest.mock import Mock, patch

import pytest # type: ignore

from blast_filter.alignment import ( # type: ignore
    find_muscle,
    run_muscle,
)


@patch("blast_filter.alignment.shutil.which")
def test_find_muscle(mock_which):
    mock_which.return_value = "/usr/local/bin/muscle"

    result = find_muscle()

    assert result == "/usr/local/bin/muscle"


@patch("blast_filter.alignment.shutil.which")
def test_find_muscle_not_installed(mock_which):
    mock_which.return_value = None

    with pytest.raises(FileNotFoundError):
        find_muscle()


@patch("blast_filter.alignment.subprocess.run")
def test_run_muscle(mock_run, tmp_path):
    input_fasta = tmp_path / "input.fasta"
    output_fasta = tmp_path / "alignment.fasta"

    input_fasta.write_text(
        ">seq1\nATGCATGC\n"
        ">seq2\nATGCGTGC\n"
    )

    def fake_run(command, capture_output, text):
        output_fasta.write_text(
            ">seq1\nATGCATGC\n"
            ">seq2\nATGCGTGC\n"
        )

        result = Mock()
        result.returncode = 0
        result.stdout = ""
        result.stderr = ""

        return result

    mock_run.side_effect = fake_run

    result = run_muscle(
        input_fasta,
        output_fasta,
        muscle_executable="/fake/muscle",
    )

    assert result == output_fasta
    assert output_fasta.exists()

    mock_run.assert_called_once()


@patch("blast_filter.alignment.subprocess.run")
def test_run_muscle_failure(mock_run, tmp_path):
    input_fasta = tmp_path / "input.fasta"
    output_fasta = tmp_path / "alignment.fasta"

    input_fasta.write_text(
        ">seq1\nATGC\n"
        ">seq2\nATGT\n"
    )

    mock_result = Mock()
    mock_result.returncode = 1
    mock_result.stdout = ""
    mock_result.stderr = "MUSCLE error"

    mock_run.return_value = mock_result

    with pytest.raises(RuntimeError):
        run_muscle(
            input_fasta,
            output_fasta,
            muscle_executable="/fake/muscle",
        )


def test_run_muscle_missing_input(tmp_path):
    input_fasta = tmp_path / "missing.fasta"
    output_fasta = tmp_path / "alignment.fasta"

    with pytest.raises(FileNotFoundError):
        run_muscle(
            input_fasta,
            output_fasta,
            muscle_executable="/fake/muscle",
        )