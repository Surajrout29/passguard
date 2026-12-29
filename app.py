"""PassGuard web app. Runs locally and never stores passwords."""
from pathlib import Path

from flask import Flask, jsonify, request, send_file

from generator import generate, load_words, passphrase_bits
from passguard import breach_count, estimate_entropy, evaluate, load_common

app = Flask(__name__)
app.config["MAX_CONTENT_LENGTH"] = 4096
COMMON = load_common()
WORDS = load_words()


@app.after_request
def no_store(response):
    response.headers["Cache-Control"] = "no-store"
    return response


def analyze(password, check_breach):
    score, rating, tips = evaluate(password, COMMON)
    result = {"score": score, "rating": rating, "tips": tips,
              "bits": round(estimate_entropy(password), 1)}
    if check_breach:
        count = breach_count(password)
        result["breaches"] = count
        if count:
            result["rating"] = "Weak"
            result["tips"] = ["This password is in known breaches. Never use it."] + tips
    return result


def password_from_request():
    data = request.get_json(silent=True)
    value = data.get("password") if isinstance(data, dict) else None
    return value if isinstance(value, str) and 0 < len(value) <= 128 else None


@app.get("/")
def index():
    return send_file(Path(__file__).with_name("index.html"))


@app.post("/strength")
def strength():
    """Local rules only, so it is safe to call while the user types."""
    password = password_from_request()
    if password is None:
        return jsonify(error="Enter 1 to 128 characters."), 400
    return jsonify(analyze(password, check_breach=False))


@app.post("/check")
def check():
    password = password_from_request()
    if password is None:
        return jsonify(error="Enter 1 to 128 characters."), 400
    return jsonify(analyze(password, check_breach=True))


@app.post("/generate")
def make_passphrase():
    data = request.get_json(silent=True)
    data = data if isinstance(data, dict) else {}
    try:
        count = int(data.get("words", 5))
        phrase = generate(count, data.get("separator", "-"), WORDS)
    except (TypeError, ValueError):
        return jsonify(error="Choose 4 to 8 words and a listed separator."), 400
    result = analyze(phrase, check_breach=True)
    result["passphrase"] = phrase
    result["bits"] = round(passphrase_bits(count, WORDS), 1)
    return jsonify(result)


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)
