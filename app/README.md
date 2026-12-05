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
- `db.py` abre `Wines.db` ao lado de `app.py` em modo de leitura e fecha a
  ligação após cada pedido. O ficheiro é uma cópia da base de dados
  reconstruída em `data/Wines.db`.
- `templates/` contains the layout, the home page and the individual page templates. `static/style.css` styles the generated HTML.
- Daniel's grape and dish views are integrated in `app.py`. The app retains his original route paths and links to the lowercase routes from the plan.
- `queries.py` contém as dez interrogações finais do Diogo a partir de
  `queries/consultas.sql`, com os parâmetros e as ligações dos resultados.
