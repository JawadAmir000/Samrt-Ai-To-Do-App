# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Overview

Minimal Flask to-do web app used for interview prep. Full CRUD over a single `Todo` model, backed by SQLite via Flask-SQLAlchemy, rendered with one Jinja2 template styled by Semantic UI (CDN, no local frontend build).

## Commands

```bash
# One-time setup
python3 -m venv venv && . venv/bin/activate
pip install Flask Flask-SQLAlchemy

# Run the app (creates db.sqlite on first launch, serves http://127.0.0.1:5000, debug on)
python app.py

# Alternative run via Flask CLI
export FLASK_APP=app.py FLASK_ENV=development
flask run
```

There is no test suite, linter, or build step configured.

## Architecture

The entire backend is `app.py` (~50 lines). Key points a change is likely to touch:

- **Single model, single template.** `Todo` (id / title / complete) in `app.py` maps 1:1 to the loop in `templates/base.html`. Adding a field means updating both the model and the template.
- **The DB schema is created by `db.create_all()`** inside the `__main__` block, so it only runs when launched via `python app.py`, not via `flask run`. There are no migrations — changing the model requires deleting `db.sqlite` (gitignored) to recreate it.
- **State-changing routes use GET, not POST.** `/update/<id>` and `/delete/<id>` are triggered by plain `<a href>` links in the template. Keep this in mind before "fixing" them — the template links must change in lockstep with the route methods.
- **Post/Redirect/Get pattern.** Every write route commits then `redirect(url_for("home"))`; `home` is the only route that reads and renders.
- **No error handling.** `update`/`delete` do `Todo.query.filter_by(id=...).first()` and use the result directly — a missing id raises on `None`.
