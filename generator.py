"""Secure passphrase generator."""
import math
import secrets
from pathlib import Path
from passguard import evaluate, load_common

WORD_FILE = Path(__file__).with_name("wordlist.txt")
SEPARATORS = ("-", ".", "_", " ")
MIN_WORDS, MAX_WORDS = 4, 8

def load_words(path=WORD_FILE):
    return path.read_text(encoding="utf-8").split()

def passphrase_bits(count, words):
    """Entropy when the attacker knows the word list."""
    return count * math.log2(len(words))

def generate(count=5, separator="-", words=None):
    """Pick random words with secrets; retry if the strength rules object."""
    if not MIN_WORDS <= count <= MAX_WORDS:
        raise ValueError("word count must be between 4 and 8")
    if separator not in SEPARATORS:
        raise ValueError("unsupported separator")
    words = words or load_words()
    common = load_common()
    for _ in range(100):
        phrase = separator.join(secrets.choice(words) for _ in range(count))
        if evaluate(phrase, common)[1] == "Strong":
            return phrase
    raise RuntimeError("could not generate a strong passphrase")