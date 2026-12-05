# Estado do projeto face ao enunciado — 5 de dezembro de 2026

Entrega no Moodle: **sexta-feira, 11 de dezembro** (relatório, BD e app).
Apresentação: semana de 14 a 18 de dezembro.

## Verificações feitas nesta data

- `python3 data/build_database.py` reconstrói `data/Wines.db` e os nove CSV;
  o resultado é igual ao que está no repositório (mesmo `.dump`).
- `PRAGMA integrity_check` = `ok`; `PRAGMA foreign_key_check` sem linhas.
- As 10 queries de `queries/queries.sql` (usadas pelo site) e de
  `queries/consultas.sql` devolvem as mesmas linhas (Q8 e Q10 mostram colunas
  diferentes).
- O site responde 200 em todas as 2405 páginas alcançáveis a partir de `/`.

## Requisitos do enunciado

| # | Requisito | Estado |
| --- | --- | --- |
| 2a | Requisitos + modelo ER (secção 1.1) | Rascunho e diagramas existem; falta texto final coerente com o esquema |
| 2b | Mapeamento para relacional, 3FN (secção 1.2) | Diagrama de 9 tabelas existe; falta texto final |
| 3 | Validação com o professor | Os diagramas "após" (12 e 17 nov.) indicam que foi feita — ver decisão D1 |
| 4a | BD SQLite com tabelas bem definidas | Feito (`data/schema.sql`) |
| 4b | Povoamento | Feito (`data/build_database.py`); texto 2.1 desatualizado (D2) |
| 4c | 10 interrogações SQL | Feitas; falta escrever a secção 2.2 |
| 4d / F1 | Página `/` com navegação para todos os dados | Feito |
| F2 | `/T` e `/T/k` para cada entidade-tipo | Parcial — ver A1–A3 |
| F3 | Endpoints das 10 interrogações | Feito (`/querie1` … `/querie10`) |
| F4 | Ligações HTML via chaves externas em cada página | Parcial — ver A1–A4 |
| F5 | SQL parametrizado | Feito (valores com `?`; nomes de tabela vêm de uma lista fixa) |
| 5a | Relatório no modelo `docs/professor/relatorio.docx` | Por fazer (secções soltas em `relatorio/seccoes/`) |
| 5b | Apresentação | Por fazer |

## Decisões que o grupo tem de tomar

- **D1 — Modelo final.** Os diagramas "após" a validação tratam Grapes,
  Harmonize e Vintages como atributos multivalor (e o relacional "após" ainda
  tem `Vintages` dentro de WINE, o que viola a 1FN). A BD implementa 9 tabelas,
  com GRAPE e HARMONIZATION como entidades. ER, relacional, `schema.sql` e o
  relatório têm de contar a mesma história.
- **D2 — N.V.** A BD atual guarda `N.V.` (VINTAGE = 30 251 linhas). O texto da
  secção 2.1 descreve o `clean_data.py`, que descarta `N.V.` (30 153 linhas).
- **D3 — Aplicação final.** Há duas aplicações: `site/` (esquema atual) e
  `historico/app-tiago/` (navegação mais completa, mas usa os nomes de colunas
  do esquema antigo). A secção 2.3 descreve a segunda.
- **D4 — Conjunto de queries.** `queries/` e `historico/app-tiago/queries.py`
  têm dois conjuntos diferentes de 10 perguntas. A secção 2.3 lista o segundo.

## Ajustes técnicos na aplicação `site/`

- **A1** — As páginas `/GRAPE/...` e `/HARMONIZATION/...` não têm ligações a
  partir do menu, e as suas ligações para `/WINE/`, `/REGION/` e `/WINERY/`
  devolvem 404 (as rotas reais estão em minúsculas).
- **A2** — `/grape/<casta>` e `/harmonization/<prato>` só mostram o nome; não
  listam os vinhos relacionados.
- **A3** — `/wine/<id>` não mostra nem liga castas, pratos ou colheitas;
  `/winery/<id>`, `/region/<id>` e `/country/<code>` não listam os registos que
  lhes estão ligados. VINTAGE não tem páginas.
- **A4** — As páginas das queries não têm ligações para os registos.
- **A5** — `/querie<n>` tem um erro ortográfico (`/query/<n>` ou `/queries/<n>`).
- **A6** — `queries/queries.sql` usa aspas duplas para texto e `LIKE` em vez de
  `=`; `queries/consultas.sql` dá o mesmo resultado e está mais limpo. Usar um
  único ficheiro.

## Por fazer até à entrega

- [ ] Decidir D1–D4.
- [ ] Secção 1 (1.1 e 1.2) no modelo do relatório, coerente com D1.
- [ ] Secção 2.1 atualizada (D2) com a tabela de registos.
- [ ] Secção 2.2: para cada query, objetivo, SQL e extrato do resultado.
- [ ] Corrigir A1–A6 e testar a app num ambiente novo (tarefa 4.4 do plano).
- [ ] Secção 2.3 atualizada para a app final.
- [ ] Capa (grupo 48, tema, nomes e números), conclusão e referências.
- [ ] Exportar o relatório em PDF; preparar o zip (relatório, BD, app) e
      testá-lo numa pasta nova antes de submeter.
- [ ] Slides e ensaio da apresentação.
