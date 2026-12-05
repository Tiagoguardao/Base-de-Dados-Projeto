-- Wines database schema (SQLite)
-- Tables are created parents-first, so foreign keys always point to an existing table.
-- SQLite only enforces foreign keys if this is switched on for each connection:
PRAGMA foreign_keys = ON;

-- Countries (Code is the two-letter code, e.g. 'BR')
CREATE TABLE COUNTRY (
    Code    TEXT NOT NULL,
    Country TEXT NOT NULL UNIQUE,
    PRIMARY KEY (Code)
);

-- Regions, each belonging to one country
CREATE TABLE REGION (
    RegionID   INTEGER PRIMARY KEY AUTOINCREMENT,
    Code       TEXT NOT NULL,
    RegionName TEXT NOT NULL UNIQUE,
    FOREIGN KEY (Code) REFERENCES COUNTRY(Code)
);

-- Wineries (the key column is called Winery; WINE.WineryID refers to it)
CREATE TABLE WINERY (
    Winery     INTEGER PRIMARY KEY,
    Website    TEXT,
    WineryName TEXT NOT NULL
);

-- Wines
CREATE TABLE WINE (
    WineID    INTEGER PRIMARY KEY,
    RegionID  INTEGER,
    WineryID  INTEGER,
    ABV       REAL,
    Body      TEXT,
    Type      TEXT,
    Elaborate TEXT,
    WineName  TEXT NOT NULL,
    Acidity   TEXT,
    FOREIGN KEY (RegionID) REFERENCES REGION(RegionID),
    FOREIGN KEY (WineryID) REFERENCES WINERY(Winery)
);

-- Vintage years of each wine (wines marked 'N.V.' have no year and are not stored)
CREATE TABLE VINTAGE (
    WineID   INTEGER NOT NULL,
    Vintages INTEGER NOT NULL,
    PRIMARY KEY (WineID, Vintages),
    FOREIGN KEY (WineID) REFERENCES WINE(WineID)
);

-- Grape varieties
CREATE TABLE GRAPE (
    Grapes TEXT NOT NULL,
    PRIMARY KEY (Grapes)
);

-- Dishes a wine pairs with
CREATE TABLE HARMONIZATION (
    Harmonizes TEXT NOT NULL,
    PRIMARY KEY (Harmonizes)
);

-- Which grapes each wine is made from
CREATE TABLE WINE_GRAPE (
    WineID INTEGER NOT NULL,
    Grapes TEXT    NOT NULL,
    PRIMARY KEY (WineID, Grapes),
    FOREIGN KEY (WineID) REFERENCES WINE(WineID),
    FOREIGN KEY (Grapes) REFERENCES GRAPE(Grapes)
);

-- Which dishes each wine pairs with
CREATE TABLE WINE_HARMONIZATION (
    WineID     INTEGER NOT NULL,
    Harmonizes TEXT    NOT NULL,
    PRIMARY KEY (WineID, Harmonizes),
    FOREIGN KEY (WineID)     REFERENCES WINE(WineID),
    FOREIGN KEY (Harmonizes) REFERENCES HARMONIZATION(Harmonizes)
);
