# Library App

A small Django application for tracking books in a personal library. Add books, lend them to a borrower, mark loans as returned, and search your catalogue.

## Requirements

- Python 3.12 or newer
- `pip`

## Run locally

Clone the repository, then run the following from the project directory.

```bash
python -m venv .venv
```

Activate the virtual environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install the dependency and create your local database:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
python manage.py migrate
```

Start the development server:

```bash
python manage.py runserver
```

Open <http://127.0.0.1:8000/> in a browser.

## Your own database

The app uses a local SQLite database named `db.sqlite3`. It is intentionally excluded from Git, while the database migrations are committed.

That means every person who clones this repository starts with a fresh, empty database. Running `python manage.py migrate` creates their own `db.sqlite3` from the included schema. Books and lending records added by one person are stored only in that person's local database and are never pushed to GitHub.

To reset your local data, stop the server, delete only your local `db.sqlite3` file, and run:

```bash
python manage.py migrate
```

## Tests

Run the test suite with:

```bash
python manage.py test
```

## Git hygiene

The `.gitignore` excludes local databases, virtual environments, Python caches, environment files, editor settings, and generated Django files. Keep migrations in version control: they are required for new clones to create the correct database structure.
