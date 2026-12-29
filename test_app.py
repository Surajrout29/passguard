from unittest.mock import MagicMock, patch

import pytest
import requests
import generator
import passguard
from app import app

client = app.test_client()

@pytest.fixture(autouse=True)
def fake_network():
    passguard._cache.clear()
    with patch("passguard.requests.get") as get:
        get.return_value = MagicMock(text="")
        yield get

def test_home_page():
    assert b'type="password"' in client.get("/").data

@pytest.mark.parametrize("separator", generator.SEPARATORS)
def test_generator_options(separator):
    words = ["apple", "river", "cloud", "stone"]
    phrase = generator.generate(6, separator, words)
    assert len(phrase.split(separator)) == 6

def test_generator_uses_secrets():
    with patch("generator.secrets.choice", return_value="maple") as choice:
        generator.generate(4, "-", ["maple"])
    assert choice.call_count == 4

def test_generator_rejects_bad_count():
    with pytest.raises(ValueError):
        generator.generate(2)

def test_typing_meter_stays_offline(fake_network):
    client.post("/strength", json={"password": "Sunrise7"})
    fake_network.assert_not_called()

def test_check_reports_breach(fake_network):
    suffix = passguard.hash_parts("password")[1]
    fake_network.return_value = MagicMock(text=f"{suffix}:42")
    response = client.post("/check", json={"password": "password"})
    assert response.json["breaches"] == 42
    assert response.json["rating"] == "Weak"

def test_offline(fake_network):
    fake_network.side_effect = requests.ConnectionError
    response = client.post("/check", json={"password": "Sunrise7"})
    assert response.json["breaches"] is None

def test_password_not_echoed():
    response = client.post("/check", json={"password": "Zk9-sample-only"})
    assert b"Zk9-sample-only" not in response.data

def test_empty_password():
    assert client.post("/check", json={"password": ""}).status_code == 400