-- Angebote: Studien, Lehrstellen, Praktika und Jobs, die PathMatch Schülern vorschlägt.
--   angebotsart        Studium, Lehre, Praktikum, Job
--   fachbereich        Informatik, Medien & Design, Technik, Wirtschaft
--   kenntnis           Kenntnisse, die zu Angeboten passen (z. B. Java, Excel)
--   anbieter           Hochschule oder Firma, die das Angebot macht
--   angebot            ein Angebot
--   angebot_kenntnis   Kenntnisse eines Angebots (n : m zwischen angebot und kenntnis)
--   angebot_hinweis    Kurztexte zu einem Angebot (Grund, erfüllte und fehlende Anforderung)
--   angebot_fakt       Fakten zu einem Angebot als Zeilen "Bezeichnung: Wert" (z. B. Dauer: 6 Semester)

CREATE TABLE IF NOT EXISTS angebotsart (
    id   BIGINT      NOT NULL AUTO_INCREMENT,
    name VARCHAR(30) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_angebotsart_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS fachbereich (
    id   BIGINT      NOT NULL AUTO_INCREMENT,
    name VARCHAR(50) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_fachbereich_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS kenntnis (
    id   BIGINT       NOT NULL AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_kenntnis_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS anbieter (
    id   BIGINT       NOT NULL AUTO_INCREMENT,
    name VARCHAR(200) NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_anbieter_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- kennung: eindeutiger Kurzname (z. B. "fhooe-se"). Das Frontend merkt sich damit die Favoriten, deshalb nie ändern.
-- ort_id: Ort, an dem das Angebot stattfindet (nicht unbedingt der Sitz des Anbieters).
-- match_basis: Demo-Übereinstimmung in Prozent für die Beispiel-Schülerin. Platzhalter, bis der Matching-Algorithmus im
--              Backend fertig ist, danach kann die Spalte entfallen.
CREATE TABLE IF NOT EXISTS angebot (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    kennung        VARCHAR(50)  NOT NULL,
    titel          VARCHAR(200) NOT NULL,
    untertitel     VARCHAR(100) NULL,
    angebotsart_id BIGINT       NOT NULL,
    fachbereich_id BIGINT       NOT NULL,
    anbieter_id    BIGINT       NOT NULL,
    ort_id         BIGINT       NOT NULL,
    aktualisiert_am DATE        NOT NULL,
    match_basis    TINYINT      NOT NULL,
    bewerbung      VARCHAR(255) NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_angebot_kennung (kennung),
    KEY idx_angebot_art (angebotsart_id),
    KEY idx_angebot_fachbereich (fachbereich_id),
    KEY idx_angebot_anbieter (anbieter_id),
    KEY idx_angebot_ort (ort_id),
    CONSTRAINT fk_angebot_art FOREIGN KEY (angebotsart_id) REFERENCES angebotsart (id),
    CONSTRAINT fk_angebot_fachbereich FOREIGN KEY (fachbereich_id) REFERENCES fachbereich (id),
    CONSTRAINT fk_angebot_anbieter FOREIGN KEY (anbieter_id) REFERENCES anbieter (id),
    CONSTRAINT fk_angebot_ort FOREIGN KEY (ort_id) REFERENCES ort (id),
    CONSTRAINT ck_angebot_match_basis CHECK (match_basis BETWEEN 0 AND 100)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- reihenfolge: Reihenfolge wie in der Angebotsliste (0 = erste Kenntnis)
CREATE TABLE IF NOT EXISTS angebot_kenntnis (
    angebot_id  BIGINT  NOT NULL,
    reihenfolge TINYINT NOT NULL,
    kenntnis_id BIGINT  NOT NULL,
    PRIMARY KEY (angebot_id, reihenfolge),
    UNIQUE KEY uk_angebot_kenntnis (angebot_id, kenntnis_id),
    KEY idx_angebot_kenntnis_kenntnis (kenntnis_id),
    CONSTRAINT fk_angebot_kenntnis_angebot FOREIGN KEY (angebot_id) REFERENCES angebot (id) ON DELETE CASCADE,
    CONSTRAINT fk_angebot_kenntnis_kenntnis FOREIGN KEY (kenntnis_id) REFERENCES kenntnis (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- art: GRUND (warum das Angebot passt), ERFUELLT (Anforderung ist erfüllt), FEHLT (Anforderung fehlt noch).
-- reihenfolge zählt über alle Hinweise eines Angebots (0, 1, 2, ...), nicht je Art.
-- Aktuell sind das Beispieltexte für die Beispiel-Schülerin. Später berechnet sie der Matching-Algorithmus.
CREATE TABLE IF NOT EXISTS angebot_hinweis (
    angebot_id  BIGINT       NOT NULL,
    reihenfolge TINYINT      NOT NULL,
    art         VARCHAR(10)  NOT NULL,
    text        VARCHAR(255) NOT NULL,
    PRIMARY KEY (angebot_id, reihenfolge),
    CONSTRAINT fk_angebot_hinweis_angebot FOREIGN KEY (angebot_id) REFERENCES angebot (id) ON DELETE CASCADE,
    CONSTRAINT ck_angebot_hinweis_art CHECK (art IN ('GRUND', 'ERFUELLT', 'FEHLT'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS angebot_fakt (
    angebot_id  BIGINT       NOT NULL,
    reihenfolge TINYINT      NOT NULL,
    bezeichnung VARCHAR(50)  NOT NULL,
    wert        VARCHAR(100) NOT NULL,
    PRIMARY KEY (angebot_id, reihenfolge),
    CONSTRAINT fk_angebot_fakt_angebot FOREIGN KEY (angebot_id) REFERENCES angebot (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
