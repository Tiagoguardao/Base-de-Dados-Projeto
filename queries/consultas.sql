-- 1. Listagem simples
-- Apresente o código e o nome de todos os países, ordenados alfabeticamente
-- pelo nome do país.
-- Ligação: CODIGO (e PAIS) -> /countries/<code>
SELECT Code AS CODIGO,
       Country AS PAIS
FROM COUNTRY
ORDER BY Country;


-- 2. Seleção, intervalo e ordenação por vários critérios
-- Quais são os vinhos do tipo Red com ABV entre 14% e 15%, inclusive?
-- Apresente o nome e o ABV, ordenados primeiro por ABV de forma decrescente
-- e depois pelo nome do vinho.
-- Ligação: WineID (VINHO) -> /wines/<id>
SELECT WineName AS VINHO,
       ABV,
       WineID
FROM WINE
WHERE Type = 'Red'
  AND ABV BETWEEN 14 AND 15
ORDER BY ABV DESC, WineName;


-- 3. Junção de quatro tabelas
-- Quais são os vinhos produzidos em Portugal? Apresente o nome do vinho,
-- o produtor, a região e o ABV. Ordene por região e depois pelo nome do vinho.
-- Ligações: WineID (VINHO) -> /wines/<id>,
-- WineryID (PRODUTOR) -> /wineries/<id>,
-- RegionID (REGIAO) -> /regions/<id>
SELECT w.WineName AS VINHO,
       wy.WineryName AS PRODUTOR,
       r.RegionName AS REGIAO,
       w.ABV,
       w.WineID,
       wy.WineryID,
       r.RegionID
FROM WINE AS w
JOIN WINERY AS wy ON wy.WineryID = w.WineryID
JOIN REGION AS r ON r.RegionID = w.RegionID
JOIN COUNTRY AS c ON c.Code = r.Code
WHERE c.Country = 'Portugal'
ORDER BY r.RegionName, w.WineName;


-- 4. Relações muitos-para-muitos
-- Quais são os vinhos feitos com Cabernet Sauvignon e recomendados para
-- acompanhar Beef? Apresente, sem repetições, o vinho e o respetivo produtor,
-- ordenados pelo nome do vinho e do produtor.
-- Ligações: WineID (VINHO) -> /wines/<id>,
-- WineryID (PRODUTOR) -> /wineries/<id>
SELECT DISTINCT w.WineName AS VINHO,
                wy.WineryName AS PRODUTOR,
                w.WineID,
                wy.WineryID
FROM WINE AS w
JOIN WINERY AS wy ON wy.WineryID = w.WineryID
JOIN "WINE-GRAPE" AS wg ON wg.WineID = w.WineID
JOIN "WINE-HARMONIZATION" AS wh ON wh.WineID = w.WineID
WHERE wg.Grapes = 'Cabernet Sauvignon'
  AND wh.Harmonize = 'Beef'
ORDER BY w.WineName, wy.WineryName;


-- 5. Agregação por país
-- Para cada país com pelo menos 20 vinhos, apresente o país, o número de
-- vinhos (NUM_VINHOS) e o ABV médio arredondado a duas casas decimais
-- (ABV_MEDIO). Ordene por número de vinhos decrescente e depois por país.
-- Ligação: Code (PAIS) -> /countries/<code>
SELECT c.Country AS PAIS,
       COUNT(*) AS NUM_VINHOS,
       ROUND(AVG(w.ABV), 2) AS ABV_MEDIO,
       c.Code
FROM COUNTRY AS c
JOIN REGION AS r ON r.Code = c.Code
JOIN WINE AS w ON w.RegionID = r.RegionID
GROUP BY c.Code, c.Country
HAVING COUNT(*) >= 20
ORDER BY NUM_VINHOS DESC, c.Country;


-- 6. Agregação sobre uma relação muitos-para-muitos
-- Quais são as castas utilizadas em pelo menos 20 vinhos? Apresente a casta,
-- o número de vinhos distintos (NUM_VINHOS) e o ABV médio desses vinhos
-- (ABV_MEDIO), arredondado a duas casas decimais. Ordene por número de vinhos
-- decrescente e depois por casta.
-- Ligação: CASTA (chave e nome visível) -> /grapes/<name>
SELECT wg.Grapes AS CASTA,
       COUNT(DISTINCT wg.WineID) AS NUM_VINHOS,
       ROUND(AVG(w.ABV), 2) AS ABV_MEDIO
FROM "WINE-GRAPE" AS wg
JOIN WINE AS w ON w.WineID = wg.WineID
GROUP BY wg.Grapes
HAVING COUNT(DISTINCT wg.WineID) >= 20
ORDER BY NUM_VINHOS DESC, wg.Grapes;


-- 7. Ausência de registos relacionados
-- Quais são os países que não têm nenhum vinho do tipo Sparkling?
-- Apresente o nome dos países por ordem alfabética.
-- Ligação: Code (PAIS) -> /countries/<code>
SELECT c.Country AS PAIS,
       c.Code
FROM COUNTRY AS c
WHERE NOT EXISTS (
    SELECT 1
    FROM REGION AS r
    JOIN WINE AS w ON w.RegionID = r.RegionID
    WHERE r.Code = c.Code
      AND w.Type = 'Sparkling'
)
ORDER BY c.Country;


-- 8. Comparação com uma média calculada
-- Quais são os produtores cujo número de vinhos é superior à média do número de
-- vinhos por produtor? Apresente o produtor e o número de vinhos (NUM_VINHOS),
-- ordenados por número decrescente e depois pelo nome do produtor.
-- Ligação: WineryID (PRODUTOR) -> /wineries/<id>
WITH VINHOS_POR_PRODUTOR AS (
    SELECT WineryID,
           COUNT(*) AS NUM_VINHOS
    FROM WINE
    GROUP BY WineryID
)
SELECT wy.WineryName AS PRODUTOR,
       v.NUM_VINHOS,
       wy.WineryID
FROM VINHOS_POR_PRODUTOR AS v
JOIN WINERY AS wy ON wy.WineryID = v.WineryID
WHERE v.NUM_VINHOS > (
    SELECT AVG(NUM_VINHOS)
    FROM VINHOS_POR_PRODUTOR
)
ORDER BY v.NUM_VINHOS DESC, wy.WineryName;


-- 9. Quantificação universal sobre um conjunto de valores
-- Quais são os vinhos recomendados para acompanhar simultaneamente Beef,
-- Lamb e Poultry? Apresente o vinho e o produtor, ordenados pelo vinho e produtor.
-- Ligações: WineID (VINHO) -> /wines/<id>,
-- WineryID (PRODUTOR) -> /wineries/<id>
SELECT w.WineName AS VINHO,
       wy.WineryName AS PRODUTOR,
       w.WineID,
       wy.WineryID
FROM WINE AS w
JOIN WINERY AS wy ON wy.WineryID = w.WineryID
JOIN "WINE-HARMONIZATION" AS wh ON wh.WineID = w.WineID
WHERE wh.Harmonize IN ('Beef', 'Lamb', 'Poultry')
GROUP BY w.WineID, w.WineName, wy.WineryID, wy.WineryName
HAVING COUNT(DISTINCT wh.Harmonize) = 3
ORDER BY w.WineName, wy.WineryName;


-- 10. Igualdade exata de conjuntos com exclusão de pares simétricos
-- Encontre pares de vinhos diferentes, de produtores diferentes mas do mesmo
-- país, que tenham o mesmo Type, Elaborate, Body, Acidity e ABV, exatamente o
-- mesmo conjunto de castas e exatamente o mesmo conjunto de pratos.
-- Cada par deve aparecer apenas uma vez. Apresente país, vinhos e produtores,
-- ordenados pelo país e pelos nomes dos vinhos.
-- Ligações: Code (PAIS) -> /countries/<code>,
-- WineID_1 (VINHO_1) -> /wines/<id>,
-- WineryID_1 (PRODUTOR_1) -> /wineries/<id>,
-- WineID_2 (VINHO_2) -> /wines/<id>,
-- WineryID_2 (PRODUTOR_2) -> /wineries/<id>
SELECT c1.Country AS PAIS,
       w1.WineName AS VINHO_1,
       wy1.WineryName AS PRODUTOR_1,
       w2.WineName AS VINHO_2,
       wy2.WineryName AS PRODUTOR_2,
       c1.Code,
       w1.WineID AS WineID_1,
       wy1.WineryID AS WineryID_1,
       w2.WineID AS WineID_2,
       wy2.WineryID AS WineryID_2
FROM WINE AS w1
JOIN WINE AS w2 ON w1.WineID < w2.WineID
JOIN REGION AS r1 ON r1.RegionID = w1.RegionID
JOIN COUNTRY AS c1 ON c1.Code = r1.Code
JOIN REGION AS r2 ON r2.RegionID = w2.RegionID
                      AND r2.Code = c1.Code
JOIN WINERY AS wy1 ON wy1.WineryID = w1.WineryID
JOIN WINERY AS wy2 ON wy2.WineryID = w2.WineryID
WHERE w1.WineryID <> w2.WineryID
  AND w1.Type = w2.Type
  AND w1.Elaborate = w2.Elaborate
  AND w1.Body = w2.Body
  AND w1.Acidity = w2.Acidity
  AND w1.ABV = w2.ABV
  AND NOT EXISTS (
      SELECT 1
      FROM "WINE-GRAPE" AS g1
      WHERE g1.WineID = w1.WineID
        AND NOT EXISTS (
            SELECT 1
            FROM "WINE-GRAPE" AS g2
            WHERE g2.WineID = w2.WineID
              AND g2.Grapes = g1.Grapes
        )
  )
  AND NOT EXISTS (
      SELECT 1
      FROM "WINE-GRAPE" AS g2
      WHERE g2.WineID = w2.WineID
        AND NOT EXISTS (
            SELECT 1
            FROM "WINE-GRAPE" AS g1
            WHERE g1.WineID = w1.WineID
              AND g1.Grapes = g2.Grapes
        )
  )
  AND NOT EXISTS (
      SELECT 1
      FROM "WINE-HARMONIZATION" AS h1
      WHERE h1.WineID = w1.WineID
        AND NOT EXISTS (
            SELECT 1
            FROM "WINE-HARMONIZATION" AS h2
            WHERE h2.WineID = w2.WineID
              AND h2.Harmonize = h1.Harmonize
        )
  )
  AND NOT EXISTS (
      SELECT 1
      FROM "WINE-HARMONIZATION" AS h2
      WHERE h2.WineID = w2.WineID
        AND NOT EXISTS (
            SELECT 1
            FROM "WINE-HARMONIZATION" AS h1
            WHERE h1.WineID = w1.WineID
              AND h1.Harmonize = h2.Harmonize
        )
  )
ORDER BY c1.Country, w1.WineName, w2.WineName;
