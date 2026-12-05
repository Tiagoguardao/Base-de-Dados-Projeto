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
        "Listagem simples",
        """
        SELECT Code AS CODIGO,
               Country AS PAIS
        FROM COUNTRY
        ORDER BY Country;
        """,
        links=(
            ("PAIS", "CODIGO", "get_country", "code"),
            ("CODIGO", "CODIGO", "get_country", "code"),
        ),
    ),
    Query(
        "Seleção e ordenação",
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
            ("WineID", "WineID", "get_wine", "wine_id"),
        ),
    ),
    Query(
        "Junções",
        """
        SELECT w.WineName AS VINHO,
               wy.WineryName AS ADEGA,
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
            ("WineID", "WineID", "get_wine", "wine_id"),
            ("ADEGA", "WineryID", "get_winery", "winery_id"),
            ("WineryID", "WineryID", "get_winery", "winery_id"),
            ("REGIAO", "RegionID", "get_region", "region_id"),
            ("RegionID", "RegionID", "get_region", "region_id"),
        ),
    ),
    Query(
        "Relações muitos-para-muitos",
        """
        SELECT DISTINCT w.WineName AS VINHO,
                        wy.WineryName AS ADEGA,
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
            ("WineID", "WineID", "get_wine", "wine_id"),
            ("ADEGA", "WineryID", "get_winery", "winery_id"),
            ("WineryID", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Agregação por país",
        """
        SELECT c.Country AS PAIS,
               COUNT(*) AS NUM_VINHOS,
               ROUND(AVG(w.ABV), ?) AS ABV_MEDIO,
               c.Code
        FROM COUNTRY AS c
        JOIN REGION AS r ON r.Code = c.Code
        JOIN WINE AS w ON w.RegionID = r.RegionID
        GROUP BY c.Code, c.Country
        HAVING COUNT(*) >= ?
        ORDER BY NUM_VINHOS DESC, c.Country;
        """,
        (2, 20),
        (
            ("PAIS", "Code", "get_country", "code"),
            ("Code", "Code", "get_country", "code"),
        ),
    ),
    Query(
        "Agregação sobre castas",
        """
        SELECT wg.Grapes AS CASTA,
               COUNT(DISTINCT wg.WineID) AS NUM_VINHOS,
               ROUND(AVG(w.ABV), ?) AS ABV_MEDIO
        FROM "WINE-GRAPE" AS wg
        JOIN WINE AS w ON w.WineID = wg.WineID
        GROUP BY wg.Grapes
        HAVING COUNT(DISTINCT wg.WineID) >= ?
        ORDER BY NUM_VINHOS DESC, wg.Grapes;
        """,
        (2, 20),
        (
            ("CASTA", "CASTA", "get_grape", "name"),
        ),
    ),
    Query(
        "Ausência",
        """
        SELECT c.Country AS PAIS,
               c.Code
        FROM COUNTRY AS c
        WHERE NOT EXISTS (
            SELECT ?
            FROM REGION AS r
            JOIN WINE AS w ON w.RegionID = r.RegionID
            WHERE r.Code = c.Code
              AND w.Type = ?
        )
        ORDER BY c.Country;
        """,
        (1, "Sparkling"),
        (
            ("PAIS", "Code", "get_country", "code"),
            ("Code", "Code", "get_country", "code"),
        ),
    ),
    Query(
        "Comparação com uma média",
        """
        WITH VINHOS_POR_ADEGA AS (
            SELECT WineryID,
                   COUNT(*) AS NUM_VINHOS
            FROM WINE
            GROUP BY WineryID
        )
        SELECT wy.WineryName AS ADEGA,
               v.NUM_VINHOS,
               wy.WineryID
        FROM VINHOS_POR_ADEGA AS v
        JOIN WINERY AS wy ON wy.WineryID = v.WineryID
        WHERE v.NUM_VINHOS > (
            SELECT AVG(NUM_VINHOS)
            FROM VINHOS_POR_ADEGA
        )
        ORDER BY v.NUM_VINHOS DESC, wy.WineryName;
        """,
        links=(
            ("ADEGA", "WineryID", "get_winery", "winery_id"),
            ("WineryID", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Quantificação universal",
        """
        SELECT w.WineName AS VINHO,
               wy.WineryName AS ADEGA,
               w.WineID,
               wy.WineryID
        FROM WINE AS w
        JOIN WINERY AS wy ON wy.WineryID = w.WineryID
        JOIN "WINE-HARMONIZATION" AS wh ON wh.WineID = w.WineID
        WHERE wh.Harmonize IN (?, ?, ?)
        GROUP BY w.WineID, w.WineName, wy.WineryName
        HAVING COUNT(DISTINCT wh.Harmonize) = ?
        ORDER BY w.WineName, wy.WineryName;
        """,
        ("Beef", "Lamb", "Poultry", 3),
        (
            ("VINHO", "WineID", "get_wine", "wine_id"),
            ("WineID", "WineID", "get_wine", "wine_id"),
            ("ADEGA", "WineryID", "get_winery", "winery_id"),
            ("WineryID", "WineryID", "get_winery", "winery_id"),
        ),
    ),
    Query(
        "Igualdade exata de conjuntos",
        """
        SELECT c1.Country AS PAIS,
               w1.WineName AS VINHO_1,
               wy1.WineryName AS ADEGA_1,
               w2.WineName AS VINHO_2,
               wy2.WineryName AS ADEGA_2,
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
              SELECT ?
              FROM "WINE-GRAPE" AS g1
              WHERE g1.WineID = w1.WineID
                AND NOT EXISTS (
                    SELECT ?
                    FROM "WINE-GRAPE" AS g2
                    WHERE g2.WineID = w2.WineID
                      AND g2.Grapes = g1.Grapes
                )
          )
          AND NOT EXISTS (
              SELECT ?
              FROM "WINE-GRAPE" AS g2
              WHERE g2.WineID = w2.WineID
                AND NOT EXISTS (
                    SELECT ?
                    FROM "WINE-GRAPE" AS g1
                    WHERE g1.WineID = w1.WineID
                      AND g1.Grapes = g2.Grapes
                )
          )
          AND NOT EXISTS (
              SELECT ?
              FROM "WINE-HARMONIZATION" AS h1
              WHERE h1.WineID = w1.WineID
                AND NOT EXISTS (
                    SELECT ?
                    FROM "WINE-HARMONIZATION" AS h2
                    WHERE h2.WineID = w2.WineID
                      AND h2.Harmonize = h1.Harmonize
                )
          )
          AND NOT EXISTS (
              SELECT ?
              FROM "WINE-HARMONIZATION" AS h2
              WHERE h2.WineID = w2.WineID
                AND NOT EXISTS (
                    SELECT ?
                    FROM "WINE-HARMONIZATION" AS h1
                    WHERE h1.WineID = w1.WineID
                      AND h1.Harmonize = h2.Harmonize
                )
          )
        ORDER BY c1.Country, w1.WineName, w2.WineName;
        """,
        (1, 1, 1, 1, 1, 1, 1, 1),
        (
            ("PAIS", "Code", "get_country", "code"),
            ("Code", "Code", "get_country", "code"),
            ("VINHO_1", "WineID_1", "get_wine", "wine_id"),
            ("WineID_1", "WineID_1", "get_wine", "wine_id"),
            ("ADEGA_1", "WineryID_1", "get_winery", "winery_id"),
            ("WineryID_1", "WineryID_1", "get_winery", "winery_id"),
            ("VINHO_2", "WineID_2", "get_wine", "wine_id"),
            ("WineID_2", "WineID_2", "get_wine", "wine_id"),
            ("ADEGA_2", "WineryID_2", "get_winery", "winery_id"),
            ("WineryID_2", "WineryID_2", "get_winery", "winery_id"),
        ),
    ),
)
