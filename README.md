# PassGuard

A command-line password strength checker written in Python.

## Legal and ethical note
Scanning or attacking systems you do not own, or do not have written permission
to test, is illegal. This project runs only on your own machine and does not
attack or scan any system. The breach check only queries the public
Pwned Passwords API.

## Run it
```bash
python -m venv .venv
.venv\Scripts\activate         # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python passguard.py
```

## Run the tests
```bash
pytest -v
```

## How it works
- **Score (out of 7):** length (up to 3) plus lowercase, uppercase, digit and symbol.
- **Patterns:** common words, years, sequences and repeats each cost 1 point.
  One pattern caps the rating at Medium; two or more make it Weak.
- **Entropy:** `length * log2(pool_size)`. It assumes random characters, so it
  overestimates the strength of predictable passwords.

## Breach check and k-anonymity
The breach check never sends your password or its full hash.

```
password
   | SHA-1 (on your computer)
   v
5BAA6 | 1E4C9B93F3F0682250B6CF8331B7EE68FD8
prefix          suffix (stays on your computer)
   |
   v   send prefix only
Pwned Passwords API
   |
   v   returns many suffixes that share that prefix, with counts
Your computer looks for its own suffix in the list
```

The service cannot tell which password in that group you were checking.
Responses are cached in memory only, and requests ask for padded replies.
Data: [Have I Been Pwned](https://haveibeenpwned.com).

## Privacy
The password is read with `getpass`, and is never printed or saved.

## Limitations
This is a learning tool. The word list is very small, and a high score does not
guarantee safety.
