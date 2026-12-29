from unittest.mock import MagicMock, patch
import pytest
import requests
import passguard
PREFIX, SUFFIX = passguard.hash_parts("password")

@pytest.fixture(autouse=True)
def clear_cache():
    passguard._cache.clear()

def fake_response(text):
    response = MagicMock()
    response.text = text
    return response

def test_hash_parts():
    assert PREFIX == "5BAA6"
    assert SUFFIX == "1E4C9B93F3F0682250B6CF8331B7EE68FD8"

@patch("passguard.requests.get")
def test_breached_password(get):
    get.return_value = fake_response(f"{'0' * 35}:2\r\n{SUFFIX}:42")
    assert passguard.breach_count("password") == 42

@patch("passguard.requests.get")
def test_not_found(get):
    get.return_value = fake_response(f"{'0' * 35}:2")
    assert passguard.breach_count("password") == 0

@patch("passguard.requests.get")
def test_only_prefix_is_sent(get):
    get.return_value = fake_response("")
    passguard.breach_count("password")
    url = get.call_args.args[0]
    assert url == passguard.RANGE_URL + PREFIX
    assert SUFFIX not in str(get.call_args)
    assert get.call_args.kwargs["timeout"] == 5

@patch("passguard.requests.get", side_effect=requests.ConnectionError)
def test_offline(get):
    assert passguard.breach_count("password") is None

@patch("passguard.requests.get")
def test_second_check_uses_cache(get):
    get.return_value = fake_response(f"{SUFFIX}:42")
    passguard.breach_count("password")
    passguard.breach_count("password")
    assert get.call_count == 1