"""PassGuard: score a password and explain how to make it stronger."""
import getpass
import hashlib
import math
import re
import sys
import warnings
from pathlib import Path

import requests

COMMON_FILE = Path(__file__).with_name("common.txt")
KEYBOARD_ROWS = ("qwertyuiop", "asdfghjkl", "zxcvbnm", "1234567890")
GUESSES_PER_SECOND = 10_000_000_000  # assumed fast offline attack
RANGE_URL = "https://api.pwnedpasswords.com/range/"
_cache = {}  # prefix -> response text, kept in memory only

def check_length(pw):
    """Return 0-3 points depending on length."""
    if len(pw) >= 16:
        return 3
    if len(pw) >= 12:
        return 2
    if len(pw) >= 8:
        return 1
    return 0

def has_lowercase(pw):
    return any(c.islower() for c in pw)

def has_uppercase(pw):
    return any(c.isupper() for c in pw)

def has_digit(pw):
    return any(c.isdigit() for c in pw)

def has_symbol(pw):
    return any(not c.isalnum() for c in pw)

def estimate_entropy(pw):
    """Estimate bits of entropy: length * log2(pool size)."""
    if not pw:
        return 0.0
    pool = 0
    for check, size in ((has_lowercase, 26), (has_uppercase, 26),
                        (has_digit, 10), (has_symbol, 33)):
        if check(pw):
            pool += size
    return len(pw) * math.log2(max(pool, 26))

def has_repeat(pw):
    """True for three identical characters in a row."""
    return re.search(r"(.)\1\1", pw.lower()) is not None

def has_sequence(pw):
    """True for runs like 'abc' or '123', or keyboard runs like 'qwer'."""
    text = pw.lower()
    for i in range(len(text) - 2):
        a, b, c = text[i:i + 3]
        if (a + b + c).isalnum() and ord(b) - ord(a) == 1 and ord(c) - ord(b) == 1:
            return True
    for i in range(len(text) - 3):
        chunk = text[i:i + 4]
        if any(chunk in row or chunk in row[::-1] for row in KEYBOARD_ROWS):
            return True
    return False

def has_year(pw):
    """True if the password contains a year from 1900 to 2099."""
    return re.search(r"(19|20)\d\d", pw) is not None

def has_common_word(pw, common):
    text = pw.lower()
    return any(len(word) >= 4 and word in text for word in common)

def find_patterns(pw, common):
    """Return one tip for each predictable pattern found."""
    found = []
    if has_common_word(pw, common):
        found.append("Avoid common words such as 'password' or 'welcome'.")
    if has_year(pw):
        found.append("Avoid years such as 2004.")
    if has_sequence(pw):
        found.append("Avoid sequences such as 'abc', '123' or 'qwerty'.")
    if has_repeat(pw):
        found.append("Avoid repeated characters such as 'aaa'.")
    return found

def load_common(path=COMMON_FILE):
    """Read the common-password list, one entry per line."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        print("Warning: common.txt not found.", file=sys.stderr)
        return set()
    return {line.strip().lower() for line in lines if line.strip()}

def evaluate(pw, common):
    """Return (score out of 7, rating, list of tips)."""
    score = check_length(pw)
    tips = []
    if len(pw) < 12:
        tips.append("Use at least 12 characters (16 or more is even better).")

    rules = [
        (has_lowercase, "Add at least one lowercase letter."),
        (has_uppercase, "Add at least one uppercase letter."),
        (has_digit, "Add at least one digit."),
        (has_symbol, "Add at least one symbol."),
    ]
    for check, tip in rules:
        if check(pw):
            score += 1
        else:
            tips.append(tip)

    patterns = find_patterns(pw, common)
    score = max(score - len(patterns), 0)
    tips += patterns

    few_unique = len(set(pw)) < 5
    if few_unique:
        tips.append("Use a wider mix of different characters.")

    # One pattern caps the rating at Medium; two or more make it Weak.
    if len(pw) < 8 or few_unique or len(patterns) >= 2:
        rating = "Weak"
    elif len(pw) >= 12 and score >= 5 and not patterns:
        rating = "Strong"
    else:
        rating = "Medium"

    if pw.lower() in common:
        score, rating = 0, "Weak"
        tips.insert(0, "This is a very common password. Choose a completely different one.")

    return score, rating, tips

def crack_time(bits, rate=GUESSES_PER_SECOND):
    """Plain-English average brute-force time."""
    seconds = 2 ** min(bits - 1, 1000) / rate
    if seconds < 1:
        return "less than a second"
    if seconds >= 31_536_000 * 1_000_000:
        return "more than a million years"
    for name, size in (("year", 31_536_000), ("day", 86_400), ("hour", 3_600),
                       ("minute", 60), ("second", 1)):
        if seconds >= size:
            amount = int(seconds // size)
            return f"about {amount:,} {name}{'' if amount == 1 else 's'}"

def hash_parts(pw):
    """Return the SHA-1 hash split into a 5-character prefix and the rest."""
    digest = hashlib.sha1(pw.encode("utf-8")).hexdigest().upper()
    return digest[:5], digest[5:]

def fetch_range(prefix):
    """Ask Pwned Passwords for all hash suffixes that share this prefix."""
    if prefix not in _cache:
        response = requests.get(
            RANGE_URL + prefix,
            headers={"Add-Padding": "true", "User-Agent": "PassGuard-student-project"},
            timeout=5,
        )
        response.raise_for_status()
        _cache[prefix] = response.text
    return _cache[prefix]

def breach_count(pw):
    """Return times seen in breaches, or None if the check could not run."""
    prefix, suffix = hash_parts(pw)
    try:
        body = fetch_range(prefix)
    except requests.RequestException:
        return None
    for line in body.splitlines():
        found, _, count = line.partition(":")
        if found == suffix:
            return int(count)
    return 0

def read_password():
    """Read a password without showing it. Refuse if it can't be hidden."""
    warnings.simplefilter("error", getpass.GetPassWarning)
    return getpass.getpass("\nEnter a password to check, or press Enter to quit (hidden): ")

def report(pw, common):
    """Print the strength and breach results for one password."""
    score, rating, tips = evaluate(pw, common)
    bits = estimate_entropy(pw)
    breaches = breach_count(pw)
    if breaches:
        rating = "Weak"
        tips.insert(0, "This password is in known breaches. Never use it.")

    print(f"\nScore: {score}/7  ->  {rating}")
    print(f"Estimated entropy: {bits:.1f} bits")
    if breaches is None:
        print("Breach check: unavailable (check your internet connection)")
    elif breaches:
        print(f"Breach check: FOUND {breaches:,} times in known breaches")
    else:
        print("Breach check: not found in known breaches")
    if breaches or pw.lower() in common or find_patterns(pw, common):
        print("Guess time: much faster than entropy suggests")
    else:
        print(f"Brute-force time at 10 billion guesses/sec: {crack_time(bits)}")
    if tips:
        print("How to improve:")
        for tip in tips:
            print(f"  - {tip}")

def main():
    common = load_common()
    while True:
        try:
            pw = read_password()
        except getpass.GetPassWarning:
            sys.exit("Cannot hide input here. Run this in a normal terminal.")
        except (EOFError, KeyboardInterrupt):
            print()
            return
        if not pw:
            return
        report(pw, common)

if __name__ == "__main__":
    main()