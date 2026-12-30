# PassGuard

**A password security dashboard that shows how strong a password is, whether it has appeared in data breaches, and how it could be guessed.**

![tests](https://github.com/Surajrout29/passguard)

## Features
- **Strength check:** score out of 7, Weak / Medium / Strong rating and tips
- **Entropy estimate:** shown in bits, with a rough brute-force time
- **Pattern detection:** common words, years, keyboard sequences and repeats
- **Breach check:** uses Have I Been Pwned with k-anonymity
- **Attacker's view:** explains which stage would catch a password
- **Passphrase generator:** 4 to 8 words, choice of separator, copy button
- **Dashboard:** live vault animation, status cards and activity log
- **Command-line version** and automated tests

## Built with
Python, Flask, Requests, pytest, HTML, CSS and JavaScript.

## Getting started
You need Python 3 and Git.

```bash
git clone https://github.com/Surajrout29/passguard.git
cd passguard
python -m venv .venv
.venv\Scripts\activate         # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

## Usage
```bash
python app.py                  # dashboard at http://127.0.0.1:5000
python passguard.py            # command-line checker
python -m pytest -v            # tests (no internet needed)
```

Open the dashboard through `python app.py`. Opening `index.html` directly will not work.

## How it works
**Rating.** Points are given for length (up to 3) and for lowercase, uppercase,
digits and symbols. Predictable patterns lower the rating.

**Breach check.** The password is never sent to the breach service.

```
password -> SHA-1 (local) -> 5-char prefix -----> Pwned Passwords API
                             rest of hash             |
                             stays local  <-- matching suffixes and counts
```

**Passphrases.** Words are chosen with Python's `secrets` module from a list of
7,776 words, giving about 12.9 bits per word (64.6 bits for five words). The
password checker counts individual characters, so it gives a much higher figure
for the same passphrase. The word-based figure is the realistic one.

## Project structure
| File | Purpose |
|---|---|
| `app.py` | Local web server |
| `index.html` | Dashboard interface |
| `passguard.py` | Strength rules, entropy, breach check, command line |
| `generator.py` | Passphrase generator |
| `common.txt` | Small common password list |
| `wordlist.txt` | Words for passphrases |
| `test_*.py` | Automated tests |

## Privacy and limitations
- The app listens only on your own computer (`127.0.0.1`).
- Passwords are not written to logs or files.
- The activity log shows the 5-character hash prefix on screen.
- Copied passphrases stay on your clipboard until you replace them.
- The common password list is small and the time estimates are rough.
- It uses Flask's development server and is not meant to be put online.

## What I learned
- A long password can still be weak if it is predictable.
- k-anonymity lets you query a service without revealing what you are looking for.
- Mocking network calls makes tests fast and reliable.

## Legal and ethical note
Scanning or attacking systems you do not own, or do not have written permission
to test, is illegal. This project runs only on your own machine and does not
attack or scan any system.

## Credits
Breach data: [Have I Been Pwned](https://haveibeenpwned.com).
Word list: [EFF long wordlist](https://www.eff.org/dice), CC BY.

## Author
Suraj Rout ([@Surajrout29](https://github.com/Surajrout29)), built during the SkillMe cybersecurity internship.

## Internship

This project was built during the remote [cybersecurity internship](https://www.skill-me-intern.in/internships/cybersecurity?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe cybersecurity internship](https://img.shields.io/static/v1?label=SkillMe&message=cybersecurity%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=4932)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=4932
