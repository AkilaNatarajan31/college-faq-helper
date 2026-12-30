from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

MAX_QUESTION_LENGTH = 300


@app.route("/", methods=["GET"])
def home():
    """Show the question web page."""
    return render_template("index.html")


@app.route("/api/ask", methods=["POST"])
def ask():
    """Validate the submitted question and return a JSON response."""
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Please enter a question."}), 400

    raw_question = data.get("question", "")

    if not isinstance(raw_question, str):
        return jsonify({"error": "Please enter a question."}), 400

    question = raw_question.strip()

    if not question:
        return jsonify({"error": "Please enter a question."}), 400

    if len(question) > MAX_QUESTION_LENGTH:
        return (
            jsonify(
                {
                    "error": (
                        f"Question is too long. Please keep it to "
                        f"{MAX_QUESTION_LENGTH} characters or fewer."
                    )
                }
            ),
            400,
        )

    return jsonify({"question": question, "message": "Question accepted."}), 200


@app.route("/health", methods=["GET"])
def health():
    """Return server health status."""
    return jsonify({"status": "ok"}), 200


if __name__ == "__main__":
    app.run(debug=True)