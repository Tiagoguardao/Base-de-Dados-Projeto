# X-Wines · CC2005 · Grupo 48

Python 3.9 or later. From this directory, create a local virtual environment,
install Flask and start the development server on loopback.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python server.py
```

Open http://127.0.0.1:9000/. To check the SQLite file, all ten queries, every
distinct internal link and representative 404 responses, run
`python verify.py` in the same environment. The link check visits the full
dataset, including the individual vintage pages.

- `server.py` starts Flask. `app.py` maps URLs to views, runs SQL and sends rows to Jinja.
- `db.py` opens `xwines.db` beside the source file, in read-only mode, and closes the connection after each request. The database is Daniel's shared `Wines.db` under the name in the work plan.
- `templates/` contains the layout, the home page and the individual page templates. `static/style.css` styles the generated HTML.
- Daniel's grape and dish views are integrated in `app.py`. The app retains his original route paths and links to the lowercase routes from the plan.
- `queries.py` is the provisional handoff for Diogo's work. When he shares his final queries and pages, replace the ten entries with his SQL, parameters and result-link mappings, or integrate his view/template files if they need distinct displays. Preserve or update the home links and rerun `python verify.py`. Update report sections 2.2 and 2.3 and refresh any affected image for the version the group submits.
