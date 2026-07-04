import json
import os
from datetime import date

from dotenv import load_dotenv
from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from openai import OpenAI

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "dev-secret-key")

# /// = relative path, //// = absolute path
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///db.sqlite'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db = SQLAlchemy(app)

# Reads OPENAI_API_KEY from the environment (loaded from .env above).
client = OpenAI()
OPENAI_MODEL = "gpt-4o-mini"


class Todo(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(100))
    complete = db.Column(db.Boolean)
    due_date = db.Column(db.String, nullable=True)  # ISO date "YYYY-MM-DD" or NULL


def parse_todos_with_ai(text):
    """Turn a free-form sentence into a list of {title, due_date} dicts.

    Returns [] for empty input, or None if the OpenAI call fails (missing key,
    network/API error) so the caller can surface a friendly message.
    """
    if not text or not text.strip():
        return []

    today = date.today().isoformat()
    system_prompt = (
        "You extract to-do items from a user's natural-language text. "
        f"Today's date is {today}. Resolve relative dates like 'tomorrow' or "
        "'Friday' into absolute dates. Respond ONLY with JSON of the form "
        '{"todos": [{"title": "string", "due_date": "YYYY-MM-DD or null"}]}. '
        "Give each todo a short, clean, imperative title. Use null for due_date "
        "when no date is mentioned."
    )

    try:
        response = client.chat.completions.create(
            model=OPENAI_MODEL,
            response_format={"type": "json_object"},
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": text},
            ],
        )
        data = json.loads(response.choices[0].message.content)
    except Exception as exc:  # missing/invalid key, network error, bad JSON
        app.logger.warning("AI parse failed: %s", exc)
        return None

    todos = []
    for item in data.get("todos", []):
        title = (item.get("title") or "").strip()
        if not title:
            continue
        due_date = item.get("due_date")
        if due_date in ("", "null"):
            due_date = None
        todos.append({"title": title, "due_date": due_date})
    return todos


@app.route("/")
def home():
    todo_list = Todo.query.all()
    return render_template("base.html", todo_list=todo_list)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title")
    new_todo = Todo(title=title, complete=False)
    db.session.add(new_todo)
    db.session.commit()
    return redirect(url_for("home"))


@app.route("/add_ai", methods=["POST"])
def add_ai():
    text = request.form.get("text")
    parsed = parse_todos_with_ai(text)

    if parsed is None:
        flash("Couldn't reach the AI service. Check your OPENAI_API_KEY and try again.")
        return redirect(url_for("home"))

    if not parsed:
        flash("No to-do items found in that text.")
        return redirect(url_for("home"))

    for item in parsed:
        db.session.add(
            Todo(title=item["title"], complete=False, due_date=item["due_date"])
        )
    db.session.commit()
    flash(f"Added {len(parsed)} to-do(s) with AI.")
    return redirect(url_for("home"))


@app.route("/update/<int:todo_id>")
def update(todo_id):
    todo = Todo.query.filter_by(id=todo_id).first()
    todo.complete = not todo.complete
    db.session.commit()
    return redirect(url_for("home"))


@app.route("/delete/<int:todo_id>")
def delete(todo_id):
    todo = Todo.query.filter_by(id=todo_id).first()
    db.session.delete(todo)
    db.session.commit()
    return redirect(url_for("home"))


if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    # Port 5000 is taken by macOS AirPlay Receiver by default; override with PORT.
    app.run(debug=True, port=int(os.environ.get("PORT", 5000)))
