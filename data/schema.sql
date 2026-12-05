PRAGMA foreign_keys = ON;

CREATE TABLE COUNTRY (
    Code TEXT PRIMARY KEY NOT NULL,
    Country TEXT NOT NULL
);

CREATE TABLE REGION (
    RegionID INTEGER PRIMARY KEY,
    Code TEXT NOT NULL,
    RegionName TEXT NOT NULL,
    FOREIGN KEY (Code) REFERENCES COUNTRY (Code)
);

CREATE TABLE WINERY (
    WineryID INTEGER PRIMARY KEY,
    Website TEXT,
    WineryName TEXT NOT NULL
);

CREATE TABLE WINE (
    WineID INTEGER PRIMARY KEY,
    RegionID INTEGER NOT NULL,
    WineryID INTEGER NOT NULL,
    ABV REAL NOT NULL CHECK (ABV BETWEEN 0 AND 100),
    Body TEXT NOT NULL,
    Type TEXT NOT NULL,
    Elaborate TEXT NOT NULL,
    WineName TEXT NOT NULL,
    Acidity TEXT NOT NULL,
    FOREIGN KEY (RegionID) REFERENCES REGION (RegionID),
    FOREIGN KEY (WineryID) REFERENCES WINERY (WineryID)
);

CREATE TABLE GRAPE (
    Grapes TEXT PRIMARY KEY NOT NULL
);

CREATE TABLE HARMONIZATION (
    Harmonizes TEXT PRIMARY KEY NOT NULL
);

-- Vintages is TEXT because the source domain contains both years and "N.V.".
CREATE TABLE VINTAGE (
    WineID INTEGER NOT NULL,
    Vintages TEXT NOT NULL
        CHECK (
            Vintages = 'N.V.'
            OR Vintages GLOB '[0-9][0-9][0-9][0-9]'
        ),
    PRIMARY KEY (WineID, Vintages),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE
);

CREATE TABLE "WINE-GRAPE" (
    WineID INTEGER NOT NULL,
    Grapes TEXT NOT NULL,
    PRIMARY KEY (WineID, Grapes),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE,
    FOREIGN KEY (Grapes) REFERENCES GRAPE (Grapes)
);

CREATE TABLE "WINE-HARMONIZATION" (
    WineID INTEGER NOT NULL,
    Harmonize TEXT NOT NULL,
    PRIMARY KEY (WineID, Harmonize),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE,
    FOREIGN KEY (Harmonize)
        REFERENCES HARMONIZATION (Harmonizes)
);

CREATE INDEX idx_region_code ON REGION (Code);
CREATE INDEX idx_wine_region ON WINE (RegionID);
CREATE INDEX idx_wine_winery ON WINE (WineryID);
CREATE INDEX idx_vintage_value ON VINTAGE (Vintages);
CREATE INDEX idx_wine_grape_grape ON "WINE-GRAPE" (Grapes);
CREATE INDEX idx_wine_harmonization_value
    ON "WINE-HARMONIZATION" (Harmonize);
