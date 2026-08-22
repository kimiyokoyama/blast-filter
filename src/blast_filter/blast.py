import re
import time
from .fasta import validate_nucleotide_sequence
import requests


BLAST_URL = "https://blast.ncbi.nlm.nih.gov/Blast.cgi"

def submit_blast(
    sequence: str,
    *,
    program: str = "blastn",
    database: str = "nt",
) -> str:
    """
    Submit a nucleotide sequence to the NCBI BLAST API.

    Parameters
    ----------
    sequence : str
        Nucleotide sequence to search.

    program : str, default="blastn"
        BLAST program to use.

    database : str, default="nt"
        NCBI BLAST database to search.

    Returns
    -------
    str
        NCBI BLAST Request ID (RID).

    Raises
    ------
    RuntimeError
        If NCBI does not return a Request ID.

    requests.HTTPError
        If the HTTP request fails.
    """

    parameters = {
        "CMD": "Put",
        "PROGRAM": program,
        "DATABASE": database,
        "QUERY": sequence,
    }

    response = requests.post(
        BLAST_URL,
        data=parameters,
        timeout=60,
    )

    response.raise_for_status()

    match = re.search(
        r"RID\s*=\s*([A-Z0-9-]+)",
        response.text,
    )

    if not match:
        raise RuntimeError(
            "NCBI BLAST did not return a Request ID (RID)."
        )

    return match.group(1)

def check_blast_status(rid: str) -> str:
    """
    Check the status of an NCBI BLAST request.

    Parameters
    ----------
    rid : str
        BLAST Request ID.

    Returns
    -------
    str
        One of:
            "WAITING"
            "READY"
            "FAILED"
            "UNKNOWN"

    Raises
    ------
    requests.HTTPError
        If the HTTP request fails.
    """

    parameters = {
        "CMD": "Get",
        "RID": rid,
        "FORMAT_OBJECT": "SearchInfo",
    }

    response = requests.get(
        BLAST_URL,
        params=parameters,
        timeout=60,
    )

    response.raise_for_status()

    match = re.search(
        r"Status=(\w+)",
        response.text,
    )

    if not match:
        return "UNKNOWN"

    return match.group(1).upper()

def wait_for_blast(
    rid: str,
    *,
    poll_interval: int = 10,
    timeout: int = 600,
) -> None:
    """
    Wait for an NCBI BLAST request to finish.

    Parameters
    ----------
    rid : str
        BLAST Request ID.

    poll_interval : int, default=10
        Seconds to wait between status checks.

    timeout : int, default=600
        Maximum number of seconds to wait.

    Raises
    ------
    RuntimeError
        If the BLAST search fails or becomes unknown.

    TimeoutError
        If the search takes longer than the allowed timeout.
    """

    start_time = time.monotonic()

    while True:
        status = check_blast_status(rid)

        if status == "READY":
            return

        if status == "FAILED":
            raise RuntimeError(
                f"BLAST request {rid} failed."
            )

        if status == "UNKNOWN":
            raise RuntimeError(
                f"BLAST request {rid} is unknown or expired."
            )

        elapsed = time.monotonic() - start_time

        if elapsed >= timeout:
            raise TimeoutError(
                f"BLAST request {rid} timed out "
                f"after {timeout} seconds."
            )

        time.sleep(poll_interval)

def get_blast_results(rid: str) -> str:
    """
    Retrieve completed BLAST results in tabular format.

    Parameters
    ----------
    rid : str
        BLAST Request ID.

    Returns
    -------
    str
        Raw tab-delimited BLAST results.

    Raises
    ------
    requests.HTTPError
        If the HTTP request fails.
    """

    parameters = {
        "CMD": "Get",
        "RID": rid,
        "FORMAT_TYPE": "Text",
        "ALIGNMENT_VIEW": "Tabular",
    }

    response = requests.get(
        BLAST_URL,
        params=parameters,
        timeout=60,
    )

    response.raise_for_status()

    return response.text

def run_blast(
    sequence: str,
    *,
    program: str = "blastn",
    database: str = "nt",
    poll_interval: int = 10,
    timeout: int = 600,
) -> str:
    """
    Submit a sequence to BLAST, wait for completion,
    and retrieve the results.

    Returns
    -------
    str
        Raw BLAST results.
    """

    rid = submit_blast(
        sequence,
        program=program,
        database=database,
    )

    wait_for_blast(
        rid,
        poll_interval=poll_interval,
        timeout=timeout,
    )

    return get_blast_results(rid)

