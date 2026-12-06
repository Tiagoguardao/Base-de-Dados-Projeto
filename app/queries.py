"""As dez interrogações finais do Diogo, a partir de queries/consultas.sql."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    title: str
    sql: str
    parameters: tuple = ()
    # Cada ligação indica a coluna visível, a coluna da chave, a vista e o argumento.
    links: tuple = ()


QUERIES = (
    Query(
        "Quais são os códigos e os nomes dos países?",
        """
        SELECT Code AS CODIGO,
               Country AS PAIS
        FROM COUNTRY
        ORDER BY Country;
        """,
        links=(
            ("PAIS", "CODIGO", "get_country", "code"),
        ),
    ),
    Query(
        "Quais são os vinhos do tipo Red com ABV entre 14% e 15%, inclusive?",
        """
        SELECT WineName AS VINHO,
               ABV,
               WineID
        FROM WINE
        WHERE Type = ?
          AND ABV BETWEEN ? AND ?
        ORDER BY ABV DESC, WineName;
        """,
        ("Red", 14, 15),
        (
            ("VINHO", "WineID", "get_wine", "wine_id"),
        ),
    ),
    Query(
        "Quais são os vinhos produzidos em Portugal?",
        """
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
        WHERE c.Country = ?
        ORDER BY r.RegionName, w.WineName;
        """,
        ("Portugal",),
        (
            ("VINHO", "WineID", "get_wine", "wine_id"),
            ("PRODUTOR", "WineryID", "get_winery", "winery_id"),
            ("REGIAO", "RegionID", "get_region", "region_id"),
        ),
    ),
    Query(
        "Quais são os vinhos feitos com Cabernet Sauvignon e recomendados para acompanhar Beef?",
        """
        SELECT DISTINCT w.WineName AS VINHO,
                        wy.WineryName AS PRODUTOR,
                        w.WineID,
                        wy.WineryID
        FROM WINE AS w
        JOIN WINERY AS wy ON wy.WineryID = w.WineryID
        JOIN "WINE-GRAPE" AS wg ON wg.WineID = w.WineID
        JOIN "WINE-HARMONIZATION" AS wh ON wh.WineID = w.WineID
        WHERE wg.Grapes = ?
          AND wh.Harmonize = ?
        ORDER BY w.WineName, wy.WineryName;
        """,
        ("Cabernet Sauvignon", "Beef"),
        (
            ("VINHO", "WineID", "get_wine", "wine_id"),
            ("PRODUTOR", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Qual é o número de vinhos e o ABV médio por país, para países com pelo menos 20 vinhos?",
        """
        SELECT c.Country AS PAIS,
               COUNT(*) AS NUM_VINHOS,
               ROUND(AVG(w.ABV), 2) AS ABV_MEDIO,
               c.Code
        FROM COUNTRY AS c
        JOIN REGION AS r ON r.Code = c.Code
        JOIN WINE AS w ON w.RegionID = r.RegionID
        GROUP BY c.Code, c.Country
        HAVING COUNT(*) >= ?
        ORDER BY NUM_VINHOS DESC, c.Country;
        """,
        (20,),
        (
            ("PAIS", "Code", "get_country", "code"),
        ),
    ),
    Query(
        "Quais são as castas utilizadas em pelo menos 20 vinhos?",
        """
        SELECT wg.Grapes AS CASTA,
               COUNT(DISTINCT wg.WineID) AS NUM_VINHOS,
               ROUND(AVG(w.ABV), 2) AS ABV_MEDIO
        FROM "WINE-GRAPE" AS wg
        JOIN WINE AS w ON w.WineID = wg.WineID
        GROUP BY wg.Grapes
        HAVING COUNT(DISTINCT wg.WineID) >= ?
        ORDER BY NUM_VINHOS DESC, wg.Grapes;
        """,
        (20,),
        (
            ("CASTA", "CASTA", "get_grape", "name"),
        ),
    ),
    Query(
        "Quais são os países que não têm nenhum vinho do tipo Sparkling?",
        """
        SELECT c.Country AS PAIS,
               c.Code
        FROM COUNTRY AS c
        WHERE NOT EXISTS (
            SELECT 1
            FROM REGION AS r
            JOIN WINE AS w ON w.RegionID = r.RegionID
            WHERE r.Code = c.Code
              AND w.Type = ?
        )
        ORDER BY c.Country;
        """,
        ("Sparkling",),
        (
            ("PAIS", "Code", "get_country", "code"),
        ),
    ),
    Query(
        "Quais são os produtores cujo número de vinhos é superior à média do número de vinhos por produtor?",
        """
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
        """,
        links=(
            ("PRODUTOR", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Quais são os vinhos recomendados para acompanhar simultaneamente Beef, Lamb e Poultry?",
        """
        SELECT w.WineName AS VINHO,
               wy.WineryName AS PRODUTOR,
               w.WineID,
               wy.WineryID
        FROM WINE AS w
        JOIN WINERY AS wy ON wy.WineryID = w.WineryID
        JOIN "WINE-HARMONIZATION" AS wh ON wh.WineID = w.WineID
        WHERE wh.Harmonize IN (?, ?, ?)
        GROUP BY w.WineID, w.WineName, wy.WineryID, wy.WineryName
        HAVING COUNT(DISTINCT wh.Harmonize) = 3
        ORDER BY w.WineName, wy.WineryName;
        """,
        ("Beef", "Lamb", "Poultry"),
        (
            ("VINHO", "WineID", "get_wine", "wine_id"),
            ("PRODUTOR", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Que pares de vinhos de produtores diferentes do mesmo país têm o mesmo perfil e os mesmos conjuntos de castas e pratos?",
        """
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
        """,
        links=(
            ("PAIS", "Code", "get_country", "code"),
            ("VINHO_1", "WineID_1", "get_wine", "wine_id"),
            ("PRODUTOR_1", "WineryID_1", "get_winery", "winery_id"),
            ("VINHO_2", "WineID_2", "get_wine", "wine_id"),
            ("PRODUTOR_2", "WineryID_2", "get_winery", "winery_id"),
        ),
    ),
)
