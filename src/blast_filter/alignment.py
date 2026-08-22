from pathlib import Path
import shutil
import subprocess


def find_muscle() -> str:
    """
    Find the MUSCLE executable on the system.

    Returns
    -------
    str
        Path to the MUSCLE executable.

    Raises
    ------
    FileNotFoundError
        If MUSCLE cannot be found on PATH.
    """

    executable = shutil.which("muscle")

    if executable is None:
        raise FileNotFoundError(
            "MUSCLE was not found on your PATH. "
            "Install MUSCLE and make sure the 'muscle' command "
            "is available from your terminal."
        )

    return executable


def run_muscle(
    input_fasta: str | Path,
    output_fasta: str | Path,
    *,
    muscle_executable: str | None = None,
) -> Path:
    """
    Align sequences using MUSCLE.

    Parameters
    ----------
    input_fasta : str | Path
        FASTA file containing unaligned sequences.

    output_fasta : str | Path
        Destination for the aligned FASTA file.

    muscle_executable : str | None, default=None
        Optional explicit path to the MUSCLE executable.
        If omitted, MUSCLE is located using the system PATH.

    Returns
    -------
    Path
        Path to the aligned FASTA file.

    Raises
    ------
    FileNotFoundError
        If the input FASTA or MUSCLE executable cannot be found.

    RuntimeError
        If MUSCLE exits with an error or does not create output.
    """

    input_fasta = Path(input_fasta)
    output_fasta = Path(output_fasta)

    if not input_fasta.exists():
        raise FileNotFoundError(
            f"Input FASTA file not found: {input_fasta}"
        )

    if not input_fasta.is_file():
        raise ValueError(
            f"Input FASTA path is not a file: {input_fasta}"
        )

    if muscle_executable is None:
        muscle_executable = find_muscle()

    output_fasta.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    command = [
        muscle_executable,
        "-align",
        str(input_fasta),
        "-output",
        str(output_fasta),
    ]

    result = subprocess.run(
        command,
        capture_output=True,
        text=True,
    )

    if result.returncode != 0:
        raise RuntimeError(
            "MUSCLE alignment failed.\n"
            f"STDOUT:\n{result.stdout}\n"
            f"STDERR:\n{result.stderr}"
        )

    if not output_fasta.exists():
        raise RuntimeError(
            "MUSCLE completed without producing "
            f"the expected output file: {output_fasta}"
        )

    return output_fasta