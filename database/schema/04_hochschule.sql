-- Hochschulen (Universitäten, Fachhochschulen, Pädagogische Hochschulen) mit ihren Studien.
--   hochschule     eine Hochschule; kennung = eigene ID "HS" + Bundesland-Ziffer + laufende Nummer (z. B. HS402 = JKU Linz),
--                  weil Hochschulen keine Schulkennzahl haben
--   studium        Bachelor- oder Diplomstudium einer Hochschule
--   studium_thema  Themengebiete eines Studiums (n : m zwischen studium und thema)

CREATE TABLE IF NOT EXISTS hochschule (
    id              BIGINT      NOT NULL,
    kennung         VARCHAR(10) NOT NULL,
    hochschultyp_id BIGINT      NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_hochschule_kennung (kennung),
    KEY idx_hochschule_typ (hochschultyp_id),
    CONSTRAINT fk_hochschule_einrichtung FOREIGN KEY (id) REFERENCES einrichtung (id) ON DELETE CASCADE,
    CONSTRAINT fk_hochschule_typ FOREIGN KEY (hochschultyp_id) REFERENCES hochschultyp (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- abschluss: BACHELOR (auch Lehramt) oder DIPLOM. Master- und Doktoratsstudien sind nicht gespeichert.
-- Studien haben Semester statt Schulstufen, deshalb gibt es hier keine Schulstufen-Spalten.
CREATE TABLE IF NOT EXISTS studium (
    id            BIGINT       NOT NULL AUTO_INCREMENT,
    hochschule_id BIGINT       NOT NULL,
    bezeichnung   VARCHAR(200) NOT NULL,
    abschluss     VARCHAR(10)  NOT NULL DEFAULT 'BACHELOR',
    PRIMARY KEY (id),
    UNIQUE KEY uk_studium_hochschule_bezeichnung (hochschule_id, bezeichnung, abschluss),
    CONSTRAINT fk_studium_hochschule FOREIGN KEY (hochschule_id) REFERENCES hochschule (id) ON DELETE CASCADE,
    CONSTRAINT ck_studium_abschluss CHECK (abschluss IN ('BACHELOR', 'DIPLOM'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS studium_thema (
    studium_id  BIGINT      NOT NULL,
    reihenfolge TINYINT     NOT NULL,
    thema       VARCHAR(20) NOT NULL,
    PRIMARY KEY (studium_id, reihenfolge),
    UNIQUE KEY uk_studium_thema (studium_id, thema),
    KEY idx_studium_thema_thema (thema),
    CONSTRAINT fk_studium_thema_studium FOREIGN KEY (studium_id) REFERENCES studium (id) ON DELETE CASCADE,
    CONSTRAINT fk_studium_thema_thema FOREIGN KEY (thema) REFERENCES thema (schluessel)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
