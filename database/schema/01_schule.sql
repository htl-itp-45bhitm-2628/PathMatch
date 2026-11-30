-- Tabelle: schule
-- Eine Zeile pro Schule aus der Schulliste (frontend/data/schulen_ooe.xml).
-- skz = Schulkennzahl (amtliche, eindeutige Nummer, z. B. 410427).

CREATE TABLE IF NOT EXISTS schule (
    id        BIGINT       NOT NULL AUTO_INCREMENT,
    skz       VARCHAR(10)  NOT NULL,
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
    KEY idx_schule_schultyp (schultyp)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
