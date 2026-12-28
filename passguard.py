"PassGuard: score a password and explain how to make it stronger."
import getpass
import sys
import warnings
from pathlib import Path

COMMON_FILE = Path(__file__).with_name("common_passwords.txt")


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


def has_pattern(pw):
    """True for runs like 'aaa', '123' or 'abc'."""
    text = pw.lower()
    for i in range(len(text) - 2):
        a, b, c = text[i:i + 3]
        if a == b == c:
            return True
        if (a + b + c).isalnum() and ord(b) - ord(a) == 1 and ord(c) - ord(b) == 1:
            return True
    return False


def load_common(path=COMMON_FILE):
    """Read the common-password list, one password per line."""
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        print("Warning: common password list not found.", file=sys.stderr)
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

    if has_pattern(pw):
        score = max(score - 1, 0)
        tips.append("Avoid repeats and sequences such as 'aaa', '123' or 'abc'.")

    if len(pw) < 8 or len(set(pw)) < 5:
        rating = "Weak"
        if len(set(pw)) < 5:
            tips.append("Use a wider mix of different characters.")
    elif len(pw) >= 12 and score >= 5:
        rating = "Strong"
    else:
        rating = "Medium"

    if pw.lower() in common:
        score, rating = 0, "Weak"
        tips.insert(0, "This is a very common password. Choose a completely different one.")

    return score, rating, tips


def read_password():
    """Read a password without showing it. Refuse if it can't be hidden."""
    warnings.simplefilter("error", getpass.GetPassWarning)
    return getpass.getpass("Enter a password to check (input is hidden): ")


def main():
    try:
        pw = read_password()
    except getpass.GetPassWarning:
        sys.exit("Cannot hide input here. Run this in a normal terminal.")
    except (EOFError, KeyboardInterrupt):
        sys.exit("\nCancelled.")

    if not pw:
        sys.exit("No password entered.")

    score, rating, tips = evaluate(pw, load_common())
    print(f"\nScore: {score}/7  ->  {rating}")
    if tips:
        print("How to improve:")
        for tip in tips:
            print(f"  - {tip}")
    else:
        print("No missing rules. Don't reuse it on other sites.")


if __name__ == "__main__":
    main()
