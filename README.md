# PassGuard

A command-line password strength checker written in Python.

## Legal and ethical note
Scanning or attacking systems you do not own, or do not have written permission
to test, is illegal. This project runs only on your own machine and does not
connect to or test any other system.

## Run it
```bash
python -m venv .venv
.venv\Scripts\activate         # macOS/Linux: source .venv/bin/activate
python passguard.py
```

## Run the tests in .venv before running the programe  
```bash
pip install pytest
pytest -v
```

## How it works
- **Score (out of 7):** length (up to 3) plus lowercase, uppercase, digit and symbol.
- **Patterns:** common words, years, sequences and repeats each cost 1 point.
  One pattern caps the rating at Medium; two or more make it Weak.
- **Entropy:** `length * log2(pool_size)`. It assumes random characters, so it
  overestimates the strength of predictable passwords.

## Privacy
The password is read with `getpass`, and is never printed or saved.

## Limitations
This is a learning tool. The word list is very small, and a high score does not
guarantee safety.

## Internship

This project was built during the remote [cybersecurity internship](https://www.skill-me-intern.in/internships/cybersecurity?utm_source=github&utm_medium=readme&utm_campaign=project_readme) at [SkillMe](https://www.skill-me-intern.in/?utm_source=github&utm_medium=readme). Each weekly milestone was reviewed and approved by the SkillMe team.

[![SkillMe cybersecurity internship](https://img.shields.io/static/v1?label=SkillMe&message=cybersecurity%20internship&color=4f46e5)](https://www.skill-me-intern.in/portfolio.html?student_id=4932)

Verified Proof of Work: https://www.skill-me-intern.in/portfolio.html?student_id=4932
