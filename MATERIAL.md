# Material do projeto — origem de cada ficheiro

Inventário de 5 de dezembro de 2026. Junta, num só sítio, o material do
professor, o material de cada elemento do grupo (pasta partilhada "Grupo 48 |
Base de Dados" no Google Drive) e o trabalho já existente neste repositório.
As somas SHA-256 completas estão em [`MATERIAL.sha256`](MATERIAL.sha256).

## Material do professor (Moodle, CC2005 — Projeto de BD)

| Ficheiro | Origem | Data |
| --- | --- | --- |
| `Bases de Dados.pdf` | Enunciado (página `index.html` do Projeto de BD, impressa em PDF) | 2026-12-03 |
| `docs/professor/relatorio.docx` | Modelo obrigatório do relatório | 2026-10-30 |
| `docs/professor/app.zip` | Esqueleto obrigatório da aplicação Flask (inclui `README.html`) | 2026-10-30 |
| `data/4-XWines/X-Wines.txt` | Descrição do dataset (do `4-XWines.zip`) | 2026-10-19 |
| `data/4-XWines/X-Wines.tsv`, `X-Wines.xlsx` | Dados do dataset (do `4-XWines.zip`, sem alterações) | 2026-10-19 |

## Planeamento

| Ficheiro | Origem | Data |
| --- | --- | --- |
| `docs/plano/BD Project - Grupo 48 (X-Wines) - Work Plan.xlsx` | Exportação do plano de trabalho partilhado (Google Sheets) | 2026-11-04 |

## Modelação (Salomé)

| Ficheiro | Conteúdo | Data |
| --- | --- | --- |
| `Modelos/fontes/Wines- modelo ER.drawio` | Fonte editável do modelo ER | 2026-11-07 |
| `Modelos/fontes/Wines- modelo relacional.drawio` | Fonte editável do modelo relacional | 2026-11-09 |
| `Modelos/historico/Wines- modelo relacional-final.jpg` | Relacional com 9 tabelas (modelo validado) | 2026-11-09 |
| `Modelos/historico/Wines- modelo ER- FINAL.jpg` | ER com GRAPE, HARMONIZATION e VINTAGE como entidades (modelo validado) | 2026-11-10 |
| `Modelos/historico/Wines- modelo ER- apos.jpg` | ER "após": Vintages, Grapes e Harmonize como atributos multivalor (não usado) | 2026-11-12 |
| `Modelos/historico/Wines- modelo relacional- apos.jpg` | Relacional "após" (6 tabelas; não usado) | 2026-11-17 |
| `Modelos/WhatsApp Image 2026-11-12 at 18.49.54.jpeg` | Cópia recomprimida do ER "após" (já existia no repositório) | 2026-11-12 |
| `Modelos/Wines- modelo relacional.jpg.png` | Relacional com 9 tabelas usado como referência visual | — |
| `Modelos/X-Wines-modelo-relacional.svg` / `.png` | Relacional de 9 tabelas com os nomes de `data/schema.sql` | 2026-12-05 |
| `relatorio/seccoes/Modelação ER e Modelação Relacional.docx` | Secção 1 da Salomé, corrigida | 2026-12-05 |

## Base de dados e povoamento (Daniel)

| Ficheiro | Conteúdo | Data |
| --- | --- | --- |
| `relatorio/seccoes/2.1 - Povoamento de tabelas (Daniel).rtf` | Secção 2.1 corrigida | 2026-12-05 |
| `data/clean_data.py` | Script de limpeza original (idêntico ao do Drive) | 2026-11-26 |
| `historico/app-daniel/schema.sql` | Esquema original (colunas `Winery`, `Grapes`, `Harmonizes`, `Vintages`) | 2026-11-21 |
| `historico/app-daniel/X-Wines.csv` | Entrada do `clean_data.py` (conversão CSV do dataset) | 2026-11-20 |
| `historico/app-daniel/app.py`, `db.py`, `templates/` | Páginas de castas e pratos (versão do Drive) | 2026-11-26 |

A base de dados gerada pelo `clean_data.py` está em
`historico/app-daniel/Wines.db` (é byte a byte igual ao `Wines.db` do Drive).

## Aplicação (Tiago)

| Ficheiro | Conteúdo | Data |
| --- | --- | --- |
| `app/` | Aplicação Flask final do Tiago, com `verify.py` e a cópia da base de dados em `app/Wines.db` | 2026-12-05 |
| `relatorio/seccoes/2.3 - Aplicação Python (Tiago).docx` | Secção 2.3 corrigida para a aplicação final, com novas capturas | 2026-12-05 |

## Pipeline e interrogações (Diogo)

| Ficheiro | Conteúdo | Data |
| --- | --- | --- |
| `data/build_database.py`, `data/schema.sql`, `data/Wines.db` e `data/csv/` | Pipeline e base de dados finais | 2026-12-05 |
| `queries/consultas.sql` | Dez interrogações finais | 2026-12-05 |
| `relatorio/seccoes/2.2 - Interrogações SQL (Diogo).md` | Objetivos, SQL e resultados das dez interrogações | 2026-12-05 |
| `historico/site-diogo/` | Versão anterior do site do Diogo | — |

## Relatório e apresentação

| Ficheiro | Conteúdo | Data |
| --- | --- | --- |
| `relatorio/Relatório - Grupo 48 (X-Wines).docx` e `relatorio/Relatório - Grupo 48 (X-Wines).pdf` | Relatório no modelo do professor, com a capa pública | 2026-12-05 |
| `apresentacao/Apresentação - Grupo 48 (X-Wines).pptx` e `apresentacao/Apresentação - Grupo 48 (X-Wines).pdf` | Slides da apresentação e plano da demonstração | 2026-12-05 |
