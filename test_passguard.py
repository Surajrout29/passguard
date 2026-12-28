import pytest

from passguard import (crack_time, estimate_entropy, evaluate, has_repeat,
                       has_sequence, has_year, load_common)

COMMON = load_common()


@pytest.mark.parametrize("pw, expected", [
    ("abc123", "Weak"),
    ("aaaaaaaaaaaaaaaa", "Weak"),
    ("Password2024!", "Weak"),
    ("Sunrise7", "Medium"),
    ("correcthorsebattery", "Medium"),
    ("T7#mq!Lz9@vRw2xK", "Strong"),
])
def test_ratings(pw, expected):
    assert evaluate(pw, COMMON)[1] == expected


def test_password2024_flags_word_and_year():
    tips = " ".join(evaluate("Password2024!", COMMON)[2])
    assert "common words" in tips
    assert "years" in tips


def test_keyboard_and_number_sequences():
    assert has_sequence("xxQWERTYxx")
    assert has_sequence("zz1234zz")
    assert not has_sequence("T7#mq!Lz9@vRw2xK")


def test_repeats_and_years():
    assert has_repeat("goooal")
    assert has_year("born2004")
    assert not has_year("room42")


def test_entropy():
    assert estimate_entropy("") == 0
    assert estimate_entropy("abcdefgh") == pytest.approx(37.6, abs=0.1)


def test_pattern_lowers_long_password():
    assert evaluate("Zk#9vLm!qwerty@Tp", COMMON)[1] != "Strong"


def test_crack_time():
    assert crack_time(10) == "less than a second"
    assert crack_time(200) == "more than a million years"
