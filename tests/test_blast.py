from unittest.mock import Mock, patch

import pytest
import requests

from blast_filter.blast import (
    check_blast_status,
    get_blast_results,
    run_blast,
    submit_blast,
    wait_for_blast,
)


@patch("blast_filter.blast.requests.post")
def test_submit_blast_returns_rid(mock_post):
    mock_response = Mock()
    mock_response.text = "RID = ABC123XYZ"
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    rid = submit_blast("ATGCATGC")

    assert rid == "ABC123XYZ"

    mock_post.assert_called_once()


@patch("blast_filter.blast.requests.post")
def test_submit_blast_missing_rid_raises_error(mock_post):
    mock_response = Mock()
    mock_response.text = "No RID returned"
    mock_response.raise_for_status.return_value = None

    mock_post.return_value = mock_response

    with pytest.raises(RuntimeError):
        submit_blast("ATGCATGC")


@patch("blast_filter.blast.requests.post")
def test_submit_blast_http_error(mock_post):
    mock_response = Mock()
    mock_response.raise_for_status.side_effect = requests.HTTPError(
        "HTTP failure"
    )

    mock_post.return_value = mock_response

    with pytest.raises(requests.HTTPError):
        submit_blast("ATGCATGC")


@patch("blast_filter.blast.requests.get")
def test_check_blast_status_ready(mock_get):
    mock_response = Mock()
    mock_response.text = "Status=READY"
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    status = check_blast_status("ABC123")

    assert status == "READY"


@patch("blast_filter.blast.requests.get")
def test_check_blast_status_waiting(mock_get):
    mock_response = Mock()
    mock_response.text = "Status=WAITING"
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    status = check_blast_status("ABC123")

    assert status == "WAITING"


@patch("blast_filter.blast.requests.get")
def test_check_blast_status_failed(mock_get):
    mock_response = Mock()
    mock_response.text = "Status=FAILED"
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    status = check_blast_status("ABC123")

    assert status == "FAILED"


@patch("blast_filter.blast.requests.get")
def test_check_blast_status_unknown_when_missing(mock_get):
    mock_response = Mock()
    mock_response.text = "Something unexpected"
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    status = check_blast_status("ABC123")

    assert status == "UNKNOWN"


@patch("blast_filter.blast.time.sleep")
@patch("blast_filter.blast.check_blast_status")
def test_wait_for_blast_waiting_then_ready(
    mock_status,
    mock_sleep,
):
    mock_status.side_effect = [
        "WAITING",
        "WAITING",
        "READY",
    ]

    wait_for_blast(
        "ABC123",
        poll_interval=1,
        timeout=60,
    )

    assert mock_status.call_count == 3
    assert mock_sleep.call_count == 2


@patch("blast_filter.blast.check_blast_status")
def test_wait_for_blast_failed(mock_status):
    mock_status.return_value = "FAILED"

    with pytest.raises(RuntimeError):
        wait_for_blast("ABC123")


@patch("blast_filter.blast.check_blast_status")
def test_wait_for_blast_unknown(mock_status):
    mock_status.return_value = "UNKNOWN"

    with pytest.raises(RuntimeError):
        wait_for_blast("ABC123")


@patch("blast_filter.blast.time.sleep")
@patch("blast_filter.blast.time.monotonic")
@patch("blast_filter.blast.check_blast_status")
def test_wait_for_blast_timeout(
    mock_status,
    mock_monotonic,
    mock_sleep,
):
    mock_status.return_value = "WAITING"

    mock_monotonic.side_effect = [
        0,
        11,
    ]

    with pytest.raises(TimeoutError):
        wait_for_blast(
            "ABC123",
            poll_interval=1,
            timeout=10,
        )

    mock_sleep.assert_not_called()


@patch("blast_filter.blast.requests.get")
def test_get_blast_results(mock_get):
    expected_results = (
        "query1\tABC123.1\t98.5\t450\t1e-50\t500.2\n"
    )

    mock_response = Mock()
    mock_response.text = expected_results
    mock_response.raise_for_status.return_value = None

    mock_get.return_value = mock_response

    results = get_blast_results("ABC123")

    assert results == expected_results


@patch("blast_filter.blast.get_blast_results")
@patch("blast_filter.blast.wait_for_blast")
@patch("blast_filter.blast.submit_blast")
def test_run_blast(
    mock_submit,
    mock_wait,
    mock_get_results,
):
    mock_submit.return_value = "ABC123"

    mock_get_results.return_value = (
        "query1\tABC123.1\t98.5\t450\t1e-50\t500.2\n"
    )

    results = run_blast(
        "ATGCATGC",
        poll_interval=1,
        timeout=60,
    )

    mock_submit.assert_called_once_with(
        "ATGCATGC",
        program="blastn",
        database="nt",
    )

    mock_wait.assert_called_once_with(
        "ABC123",
        poll_interval=1,
        timeout=60,
    )

    mock_get_results.assert_called_once_with(
        "ABC123"
    )

    assert "ABC123.1" in results