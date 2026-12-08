# Base de Dados — Projeto X-Wines

Este projeto normaliza o dataset X-Wines em nove tabelas relacionais, cria uma
base de dados SQLite e disponibiliza os dados através de uma aplicação Flask.

## Organização

- [`app/`](app/): aplicação Flask final (o site do Diogo, com as páginas das
  colheitas e as ligações nos resultados das queries).
- [`queries/`](queries/): perguntas e interrogações finais do Diogo em
  [`queries.sql`](queries/queries.sql).
- [`data/`](data/): dataset original, pipeline de normalização, esquema SQL,
  CSVs normalizados e base de dados SQLite.
- [`Modelos/`](Modelos/): diagramas ER e relacional, fontes draw.io
  (`fontes/`) e versões anteriores (`historico/`).
- [`docs/`](docs/): material do professor (modelo do relatório, esqueleto
  da app) e plano de trabalho do grupo.
- [`relatorio/`](relatorio/): secções do relatório já escritas.
- [`historico/`](historico/): versões anteriores da app e do esquema. O site
  do Diogo, como estava a 5 de dezembro, está em [`historico/site-diogo/`](historico/site-diogo/).
- [`MATERIAL.md`](MATERIAL.md): origem de cada ficheiro;
  [`ESTADO.md`](ESTADO.md): estado face ao enunciado e tarefas em falta.

## Executar a aplicação

```bash
python3 -m venv .venv
. .venv/bin/activate
python -m pip install flask
python3 app/server.py
```

Depois, abra <http://localhost:9000>. A aplicação usa `data/Wines.db` e lê as
queries de `queries/queries.sql` e as perguntas de `queries/perguntas.json`.

## Reconstruir a base de dados

```bash
python3 -m pip install -r data/requirements.txt
python3 data/build_database.py
```

Os caminhos predefinidos do pipeline apontam para os ficheiros dentro de
`data/`, independentemente da diretoria atual.

O esquema (`data/schema.sql`) define as nove tabelas `COUNTRY`, `REGION`,
`WINERY`, `WINE`, `VINTAGE`, `GRAPE`, `"WINE-GRAPE"`, `HARMONIZATION` e
`"WINE-HARMONIZATION"` (em SQL, os nomes com hífen requerem aspas duplas),
com um ficheiro CSV correspondente por tabela em `data/csv/`.
