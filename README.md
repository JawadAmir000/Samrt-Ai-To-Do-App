Simple Flask Todo App using SQLAlchemy and SQLite database.

For styling [semantic-ui](https://semantic-ui.com/) is used.

### Setup
Create project with virtual environment

```console
$ mkdir myproject
$ cd myproject
$ python3 -m venv venv
```

Activate it
```console
$ . venv/bin/activate
```

or on Windows
```console
venv\Scripts\activate
```

Install dependencies
```console
$ pip install -r requirements.txt
```

### AI setup (natural-language add)

This app can turn a free-form sentence (e.g. *"buy milk tomorrow and call the dentist on Friday"*)
into multiple structured to-dos using the OpenAI API. Add your key to a `.env` file
in the project root:

```console
OPENAI_API_KEY=sk-your-key-here
```

Without a valid key the AI box shows a friendly error; the rest of the app still works.

Set environment variables in terminal
```console
$ export FLASK_APP=app.py
$ export FLASK_ENV=development
```

or on Windows
```console
$ set FLASK_APP=app.py
$ set FLASK_ENV=development
```

Run the app
```console
$ flask run
```
