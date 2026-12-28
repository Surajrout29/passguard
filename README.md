# PassGuard

A command-line password strength checker written in Python.

## Legal and ethical note
Scanning or attacking systems you do not own, or do not have written permission
to test, is illegal. This project runs only on your own machine and does not
connect to or test any other system.

## Run it
```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .venv\Scripts\activate
python passguard.py
```

## How it scores (out of 7)
- Length: 8+ = 1, 12+ = 2, 16+ = 3
- One point each for lowercase, uppercase, digit and symbol
- Minus 1 for repeats or sequences (`aaa`, `123`, `abc`)

**Weak:** common password, under 8 characters, or fewer than 5 different characters.
**Strong:** 12+ characters and a score of 5 or more.
**Medium:** everything else.

## Privacy
The password is read with `getpass`, and is never printed or saved.

## Limitations
This is a learning tool. A high score does not guarantee safety: the common list
is very small and only simple patterns are detected. Current guidance from OWASP
and NIST favours length and blocking known-bad passwords over character-type rules.
