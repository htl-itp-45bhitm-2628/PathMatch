-- Tabelle: schule
-- Eine Zeile pro Schule oder Hochschule. Quellen:
--   frontend/data/schulen_ooe.xml            -> kategorie 'SCHULE'     (Schulen in Oberösterreich)
--   frontend/data/hochschulen_oesterreich.xml -> kategorie 'HOCHSCHULE' (Universitäten, FH, PH in ganz Österreich)
-- skz = Schulkennzahl (amtliche, eindeutige Nummer, z. B. 410427). Hochschulen haben keine Schulkennzahl,
--       sie bekommen eine eigene ID: "HS" + Bundesland-Nummer + laufende Nummer, z. B. HS402 (JKU Linz).

CREATE TABLE IF NOT EXISTS schule (
    id        BIGINT       NOT NULL AUTO_INCREMENT,
    skz       VARCHAR(10)  NOT NULL,
    kategorie VARCHAR(20)  NOT NULL DEFAULT 'SCHULE',
    name      VARCHAR(200) NOT NULL,
    schultyp  VARCHAR(100) NULL,
    strasse   VARCHAR(100) NULL,
    plz       VARCHAR(10)  NULL,
    ort       VARCHAR(100) NULL,
    telefon   VARCHAR(50)  NULL,
    fax       VARCHAR(50)  NULL,
    email     VARCHAR(150) NULL,
    webseite  VARCHAR(255) NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_schule_skz (skz),
    KEY idx_schule_name (name),
    KEY idx_schule_schultyp (schultyp),
    KEY idx_schule_kategorie (kategorie),
    CONSTRAINT ck_schule_kategorie CHECK (kategorie IN ('SCHULE', 'HOCHSCHULE'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
