-- Tabelle: einrichtung
-- Oberbegriff für Schulen und Hochschulen. Hier stehen die Angaben, die beide haben (Name, Adresse, Kontakt).
-- Jede Einrichtung ist entweder eine Schule (Tabelle schule) oder eine Hochschule (Tabelle hochschule);
-- beide verwenden dieselbe id wie die Einrichtung (1 : 1).

CREATE TABLE IF NOT EXISTS einrichtung (
    id       BIGINT       NOT NULL AUTO_INCREMENT,
    name     VARCHAR(200) NOT NULL,
    strasse  VARCHAR(100) NULL,
    ort_id   BIGINT       NULL,
    telefon  VARCHAR(50)  NULL,
    fax      VARCHAR(50)  NULL,
    email    VARCHAR(150) NULL,
    webseite VARCHAR(255) NULL,
    PRIMARY KEY (id),
    KEY idx_einrichtung_name (name),
    KEY idx_einrichtung_ort (ort_id),
    CONSTRAINT fk_einrichtung_ort FOREIGN KEY (ort_id) REFERENCES ort (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
