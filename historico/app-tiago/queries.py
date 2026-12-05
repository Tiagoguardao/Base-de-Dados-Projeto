"""Provisional query set for local integration. Replace with Diogo's handoff."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Query:
    title: str
    sql: str
    parameters: tuple = ()
    # Three values per link: SQL column, Flask view name, view argument.
    links: tuple = ()


QUERIES = (
    Query(
        "Quais são os 10 vinhos com maior teor alcoólico?",
        """
        SELECT WineID, WineName, Type, ABV
        FROM WINE
        WHERE ABV IS NOT NULL
        ORDER BY ABV DESC, WineID
        LIMIT ?
        """,
        (10,),
        (("WineID", "get_wine", "wine_id"),),
    ),
    Query(
        "Quantos vinhos tem cada região de Portugal?",
        """
        SELECT REGION.RegionID, RegionName, COUNT(WINE.WineID) AS Vinhos
        FROM REGION
        LEFT JOIN WINE ON WINE.RegionID = REGION.RegionID
        WHERE REGION.Code = ?
        GROUP BY REGION.RegionID, RegionName
        ORDER BY Vinhos DESC, RegionName
        """,
        ("PT",),
        (("RegionID", "get_region", "region_id"),),
    ),
    Query(
        "Quantas regiões e quantos produtores há por país?",
        """
        SELECT COUNTRY.Code, Country, COUNT(DISTINCT REGION.RegionID) AS Regioes,
               COUNT(DISTINCT WineryID) AS Produtores
        FROM COUNTRY
        LEFT JOIN REGION ON REGION.Code = COUNTRY.Code
        LEFT JOIN WINE ON WINE.RegionID = REGION.RegionID
        GROUP BY COUNTRY.Code, Country
        ORDER BY Produtores DESC, Country
        """,
        links=(("Code", "get_country", "code"),),
    ),
    Query(
        "Qual é o teor alcoólico médio dos tipos com pelo menos 10 valores registados?",
        """
        SELECT Type, COUNT(ABV) AS Vinhos, ROUND(AVG(ABV), 2) AS ABV_Medio
        FROM WINE
        WHERE Type IS NOT NULL
        GROUP BY Type
        HAVING COUNT(ABV) >= ?
        ORDER BY ABV_Medio DESC, Type
        """,
        (10,),
    ),
    Query(
        "Que vinhos têm um teor alcoólico pelo menos 5 pontos acima da média do seu tipo?",
        """
        SELECT w.WineID, w.WineName, w.Type, w.ABV
        FROM WINE AS w
        WHERE w.ABV >= ? + (
            SELECT AVG(peer.ABV) FROM WINE AS peer WHERE peer.Type = w.Type
        )
        ORDER BY w.ABV DESC, w.WineID
        """,
        (5,),
        (("WineID", "get_wine", "wine_id"),),
    ),
    Query(
        "Que castas são usadas em pelo menos cinco países?",
        """
        SELECT wg.Grapes, COUNT(DISTINCT r.Code) AS Paises
        FROM WINE_GRAPE AS wg
        JOIN WINE AS w ON w.WineID = wg.WineID
        JOIN REGION AS r ON r.RegionID = w.RegionID
        GROUP BY wg.Grapes
        HAVING COUNT(DISTINCT r.Code) >= ?
        ORDER BY Paises DESC, wg.Grapes
        """,
        (5,),
        (("Grapes", "get_grape", "name"),),
    ),
    Query(
        "Que vinhos não têm anos de colheita registados?",
        """
        SELECT w.WineID, w.WineName, w.Type
        FROM WINE AS w
        WHERE NOT EXISTS (SELECT 1 FROM VINTAGE AS v WHERE v.WineID = w.WineID)
        ORDER BY w.WineName, w.WineID
        """,
        links=(("WineID", "get_wine", "wine_id"),),
    ),
    Query(
        "Quais são os 10 pares de castas mais comuns no mesmo vinho?",
        """
        SELECT a.Grapes AS Casta_1, b.Grapes AS Casta_2, COUNT(*) AS Vinhos
        FROM WINE_GRAPE AS a
        JOIN WINE_GRAPE AS b ON b.WineID = a.WineID AND a.Grapes < b.Grapes
        GROUP BY a.Grapes, b.Grapes
        ORDER BY Vinhos DESC, Casta_1, Casta_2
        LIMIT ?
        """,
        (10,),
        (("Casta_1", "get_grape", "name"), ("Casta_2", "get_grape", "name")),
    ),
    Query(
        "Quais são os 10 pratos associados à maior variedade de castas?",
        """
        SELECT h.Harmonizes AS Prato, COUNT(DISTINCT g.Grapes) AS Castas
        FROM WINE_HARMONIZATION AS h
        JOIN WINE_GRAPE AS g ON g.WineID = h.WineID
        GROUP BY h.Harmonizes
        ORDER BY Castas DESC, Prato
        LIMIT ?
        """,
        (10,),
        (("Prato", "get_dish", "name"),),
    ),
    Query(
        "Que vinhos dos produtores com pelo menos cinco vinhos atingem o máximo de ABV de cada produtor?",
        """
        WITH producer_max AS (
            SELECT WineryID, MAX(ABV) AS MaxABV
            FROM WINE
            GROUP BY WineryID
            HAVING COUNT(*) >= ?
        )
        SELECT r.Winery, r.WineryName, w.WineID, w.WineName, w.ABV
        FROM producer_max AS p
        JOIN WINERY AS r ON r.Winery = p.WineryID
        JOIN WINE AS w ON w.WineryID = p.WineryID AND w.ABV = p.MaxABV
        ORDER BY r.WineryName, r.Winery, w.WineID
        """,
        (5,),
        (("Winery", "get_winery", "winery_id"), ("WineID", "get_wine", "wine_id")),
    ),
)
