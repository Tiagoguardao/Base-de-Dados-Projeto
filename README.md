# Base de Dados — Projeto X-Wines

Este projeto normaliza o dataset X-Wines em nove tabelas relacionais, cria uma
base de dados SQLite e disponibiliza os dados através de uma aplicação Flask.

## Organização

- [`site/`](site/): aplicação Flask, templates, CSS e documentação do site.
- [`queries/`](queries/): perguntas, queries utilizadas no site, rascunhos e
  soluções SQL de referência.
- [`data/`](data/): dataset original, pipeline de normalização, esquema SQL,
  CSVs normalizados e base de dados SQLite.
- [`Modelos/`](Modelos/): diagramas ER e relacional, fontes draw.io
  (`fontes/`) e versões anteriores (`historico/`).
- [`docs/`](docs/): material do professor (modelo do relatório, esqueleto
  da app) e plano de trabalho do grupo.
- [`relatorio/`](relatorio/): secções do relatório já escritas.
- [`historico/`](historico/): versões anteriores da app e do esquema.
- [`MATERIAL.md`](MATERIAL.md): origem de cada ficheiro;
  [`ESTADO.md`](ESTADO.md): estado face ao enunciado e tarefas em falta.

## Executar o site

```bash
conda activate base
python3 site/server.py
```

Depois, abra <http://localhost:9000>.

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
