PRAGMA foreign_keys = ON;

CREATE TABLE COUNTRY (
    Code TEXT NOT NULL PRIMARY KEY,
    Country TEXT NOT NULL
);

CREATE TABLE REGION (
    RegionID INTEGER NOT NULL PRIMARY KEY,
    Code TEXT NOT NULL,
    RegionName TEXT NOT NULL,
    FOREIGN KEY (Code) REFERENCES COUNTRY (Code)
);

CREATE TABLE WINERY (
    WineryID INTEGER NOT NULL PRIMARY KEY,
    Website TEXT,
    WineryName TEXT NOT NULL
);

CREATE TABLE WINE (
    WineID INTEGER NOT NULL PRIMARY KEY,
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
    Grape TEXT NOT NULL PRIMARY KEY
);

CREATE TABLE HARMONIZATION (
    Harmonization TEXT NOT NULL PRIMARY KEY
);

-- Vintage is TEXT because the source domain contains both years and "N.V.".
CREATE TABLE VINTAGE (
    WineID INTEGER NOT NULL,
    Vintage TEXT NOT NULL
        CHECK (
            Vintage = 'N.V.'
            OR Vintage GLOB '[0-9][0-9][0-9][0-9]'
        ),
    PRIMARY KEY (WineID, Vintage),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE
);

CREATE TABLE WINE_GRAPE (
    WineID INTEGER NOT NULL,
    Grape TEXT NOT NULL,
    PRIMARY KEY (WineID, Grape),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE,
    FOREIGN KEY (Grape) REFERENCES GRAPE (Grape)
);

CREATE TABLE WINE_HARMONIZATION (
    WineID INTEGER NOT NULL,
    Harmonization TEXT NOT NULL,
    PRIMARY KEY (WineID, Harmonization),
    FOREIGN KEY (WineID) REFERENCES WINE (WineID) ON DELETE CASCADE,
    FOREIGN KEY (Harmonization)
        REFERENCES HARMONIZATION (Harmonization)
);

CREATE INDEX idx_region_code ON REGION (Code);
CREATE INDEX idx_wine_region ON WINE (RegionID);
CREATE INDEX idx_wine_winery ON WINE (WineryID);
CREATE INDEX idx_vintage_value ON VINTAGE (Vintage);
CREATE INDEX idx_wine_grape_grape ON WINE_GRAPE (Grape);
CREATE INDEX idx_wine_harmonization_value
    ON WINE_HARMONIZATION (Harmonization);
