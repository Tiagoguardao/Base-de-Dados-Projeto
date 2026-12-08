# Estado do projeto face ao enunciado — 5 de dezembro de 2026

Entrega no Moodle: **sexta-feira, 11 de dezembro** (relatório, BD e app).
Apresentação: semana de 14 a 18 de dezembro.

## Verificações feitas nesta data

- O ficheiro `data/Wines.db` passou a verificação de integridade e de chaves
  externas. A aplicação usa este ficheiro.
- As dez interrogações de `queries/queries.sql` foram executadas em
  `data/Wines.db`. O relatório inclui o SQL, as cinco primeiras linhas e o
  total de cada resultado.
- Um teste que segue todas as ligações a partir de `/` deu HTTP 200 em 32 658
  páginas (8 de dezembro de 2026), também a partir do zip de entrega.

## Requisitos do enunciado

| # | Requisito | Estado |
| --- | --- | --- |
| 2a | Requisitos + modelo ER (secção 1.1) | Feito, com o diagrama validado |
| 2b | Mapeamento para relacional, 3FN (secção 1.2) | Feito, com o diagrama validado, as chaves e a justificação da 3FN |
| 3 | Validação com o professor | Feita, conforme D1 |
| 4a | BD SQLite com tabelas bem definidas | Feito (`data/schema.sql`) |
| 4b | Povoamento | Feito (`data/build_database.py` e secção 2.1) |
| 4c | 10 interrogações SQL | Feitas (`queries/queries.sql` e secção 2.2) |
| 4d / F1 | Página inicial com acesso aos dados | Feito |
| F2 | Listas e detalhes das entidades | Feito, incluindo colheitas |
| F3 | Endpoints das 10 interrogações | Feito (`/querie1` a `/querie10`) |
| F4 | Ligações HTML entre registos relacionados | Feito pelas chaves externas; nos resultados, só as queries 1, 6, 8 e 10 devolvem colunas de chave e têm ligações |
| F5 | SQL parametrizado | Feito, com parâmetros para os valores recebidos nos pedidos |
| 5a | Relatório no modelo do professor | Feito, em DOCX e PDF. Falta preencher a capa da cópia de entrega |
| 5b | Apresentação | Slides feitos, em PPTX e PDF. Falta o ensaio |

## Decisões do grupo

- **D1 — Modelo final.** O relatório usa os diagramas finais da Salomé,
  validados pelo professor. GRAPE e HARMONIZATION são entidades e VINTAGE é
  uma entidade fraca. As tabelas de ligação são `WINE-GRAPE` e
  `WINE-HARMONIZATION`.
- **D2 — N.V.** O valor N.V. é válido e fica em VINTAGE. A tabela tem 30 251
  registos.
- **D3 — Aplicação final.** A aplicação em `app/` é o site do Diogo, com as
  páginas de VINTAGE e as ligações nos resultados das queries (8 de dezembro de 2026).
- **D4 — Interrogações finais.** A aplicação e a secção 2.2 usam as dez
  interrogações do Diogo em `queries/queries.sql`.

## Por fazer pelo grupo

- [ ] Preencher os nomes completos e os números mecanográficos na capa da
      cópia privada do relatório.
- [ ] Submeter o relatório, a base de dados e a aplicação no Moodle até 11 de
      dezembro.
- [ ] Ensaiar a apresentação e a demonstração da aplicação.
