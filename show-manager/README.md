![Show manager: a REST API and text menu for what to watch next](docs/banner.png)

# Show manager

[![tests](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml/badge.svg)](https://github.com/dianaalexanyan/portfolio/actions/workflows/tests.yml) ![Python](docs/badges/python-a33a08.svg) ![FastAPI](docs/badges/fastapi-a33a08.svg) ![SQLAlchemy](docs/badges/sqlalchemy-a33a08.svg) ![SQLite](docs/badges/sqlite-a33a08.svg) ![pytest](docs/badges/pytest-a33a08.svg)

A REST API and a text menu for keeping track of shows: what to watch, what you have watched and how you rated it. It also suggests shows from the genres you watch.

Built with Python, FastAPI, SQLAlchemy and SQLite.

## What it does

- **Keeps a library of shows** with genre, length and rating
- **Gives each user a watchlist.** When you mark a show as watched and rate it, it leaves the list
- **Suggests what to watch next** from the genres you have already watched
- **Counts your history:** shows watched, total minutes and how many from each genre
- **Works two ways:** through the API or a text menu in the terminal, with the same data

## Run it

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -e ".[dev]"

show-manager-init                # optional: fill the database with sample shows
show-manager-api                 # http://127.0.0.1:8000/docs
```

Prefer the terminal? `show-manager-menu` opens a text menu that uses the same database.

Data is saved in `data/show_manager.db`. Set `SHOW_MANAGER_DB_DIR` to use another folder.

## API

Open `/docs` to see every endpoint and try it in the browser.

![The interactive API page](docs/api.png)

| What | Endpoints |
|---|---|
| Shows | `GET, POST /shows` and `GET, PATCH, DELETE /shows/{id}` |
| Users | `GET, POST /users` and `GET, PATCH, DELETE /users/{id}` |
| Watchlist | `GET /users/{id}/watchlist`, `POST /users/{id}/watchlist/{show_id}` |
| Watched | `GET /users/{id}/watched`, `POST /users/{id}/watched/{show_id}?rating=9` |
| Suggestions and stats | `GET /users/{id}/recommendations`, `GET /users/{id}/stats` |

```bash
curl -X POST http://127.0.0.1:8000/shows -H "content-type: application/json" \
  -d '{"title": "Interstellar", "genre": "adventure", "duration": 169, "rating": 8.7}'
```

## Code

| File | Job |
|---|---|
| `api.py` | HTTP endpoints |
| `service.py` | Rules and database queries, shared by the API and the menu |
| `models.py`, `schemas.py` | Database tables, and checks on incoming data |
| `initializer.py` | Sample data, made with threads and processes |

Run the tests with `pytest`.

There is no sign-in, so run it on your own computer only.
