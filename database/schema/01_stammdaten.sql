-- Stammdaten (Nachschlagetabellen): Werte, die sich selten ändern und auf die andere Tabellen verweisen.
--   bundesland     die 9 Bundesländer (id = Ziffer wie in der Schulkennzahl: 4 = Oberösterreich)
--   ort            Postleitzahl + Ortsname, gehört zu einem Bundesland (mit Koordinaten, wenn für Entfernungen gebraucht)
--   thema          Themengebiete, mit denen Zweige und Studien beschrieben werden
--   schultyp       Arten von Schulen (AHS, Technische, Berufsschule, ...)
--   hochschultyp   Arten von Hochschulen (Universität, Fachhochschule, ...)

CREATE TABLE IF NOT EXISTS bundesland (
    id   TINYINT     NOT NULL,
    name VARCHAR(30) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_bundesland_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS ort (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    plz           VARCHAR(10)  NOT NULL,
    name          VARCHAR(100) NOT NULL,
    bundesland_id TINYINT      NOT NULL,
    -- Koordinaten (Grad) für Entfernungen. Nur gefüllt, wo sie gebraucht werden (aktuell: Orte der Angebote).
    breitengrad   DECIMAL(8,5) NULL,
    laengengrad   DECIMAL(8,5) NULL,
    PRIMARY KEY (id),
    -- Eine PLZ kann mehrere Ortsnamen haben (z. B. 5280 Braunau und Braunau am Inn), deshalb ist PLZ + Name eindeutig
    UNIQUE KEY uk_ort_plz_name (plz, name),
    KEY idx_ort_name (name),
    KEY idx_ort_bundesland (bundesland_id),
    CONSTRAINT fk_ort_bundesland FOREIGN KEY (bundesland_id) REFERENCES bundesland (id),
    CONSTRAINT ck_ort_koordinaten CHECK (
        (breitengrad IS NULL AND laengengrad IS NULL)
        OR (breitengrad BETWEEN -90 AND 90 AND laengengrad BETWEEN -180 AND 180))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- schluessel: gleiche Kürzel wie im Frontend (prog, design, tech, biz, sci, lang)
CREATE TABLE IF NOT EXISTS thema (
    schluessel  VARCHAR(20) NOT NULL,
    bezeichnung VARCHAR(50) NOT NULL,
    PRIMARY KEY (schluessel),
    UNIQUE KEY uk_thema_bezeichnung (bezeichnung)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS schultyp (
    id   BIGINT       NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_schultyp_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS hochschultyp (
    id   BIGINT       NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_hochschultyp_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
