from pathlib import Path
import re

from flask import Flask, render_template, request

from faq_reader import read_faq

app = Flask(__name__)

FAQ_PATH = Path(__file__).parent / "data" / "faq.md"
NOT_FOUND_MESSAGE = "Sorry, I could not find that in the FAQ."

# Common filler words to ignore when matching questions.
STOP_WORDS = {
    "a", "an", "and", "are", "at", "be", "by", "can", "could", "did", "do",
    "does", "for", "from", "how", "i", "if", "in", "is", "it", "its", "may",
    "me", "my", "of", "on", "or", "should", "tell", "that", "the", "this",
    "to", "was", "we", "were", "what", "when", "where", "which", "who", "why",
    "will", "with", "would", "you", "your", "about",
}

FAQ_SECTIONS = read_faq(FAQ_PATH)


def get_words(text):
    """Return a set of simple lowercase keywords from text."""
    words = re.findall(r"[a-z0-9]+", text.lower())
    cleaned = set()

    for word in words:
        if word in STOP_WORDS:
            continue
        if len(word) > 3 and word.endswith("s"):
            word = word[:-1]
        cleaned.add(word)

    return cleaned


def find_answer(question, sections):
    """Find the best matching FAQ section using plain word matching."""
    question_words = get_words(question)

    if not question_words:
        return "", NOT_FOUND_MESSAGE

    best_section = None
    best_score = 0

    for section in sections:
        title_words = get_words(section["title"])
        text_words = get_words(section["text"])

        # Matches in the title count extra (2 points each).
        title_matches = len(question_words & title_words)
        text_matches = len(question_words & text_words)
        score = (title_matches * 2) + text_matches

        if score > best_score:
            best_score = score
            best_section = section

    if best_section is None:
        return "", NOT_FOUND_MESSAGE

    return best_section["title"], best_section["text"]


@app.route("/", methods=["GET", "POST"])
def home():
    question = ""
    answer_title = ""
    answer = ""

    if request.method == "POST":
        question = request.form.get("question", "").strip()
        if question:
            answer_title, answer = find_answer(question, FAQ_SECTIONS)

    return render_template(
        "index.html",
        question=question,
        answer_title=answer_title,
        answer=answer,
    )


if __name__ == "__main__":
    app.run(debug=True)