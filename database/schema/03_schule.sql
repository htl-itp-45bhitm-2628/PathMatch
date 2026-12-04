-- Schulen mit ihren Zweigen.
--   schule        eine Schule; skz = Schulkennzahl (amtliche, eindeutige Nummer, z. B. 410427)
--   zweig         Ausbildungszweig (Fachrichtung) einer Schule, z. B. "Informatik – Smart Cyber Systems"
--   zweig_thema   Themengebiete eines Zweigs (n : m zwischen zweig und thema)

CREATE TABLE IF NOT EXISTS schule (
    id          BIGINT      NOT NULL,
    skz         VARCHAR(10) NOT NULL,
    schultyp_id BIGINT      NOT NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_schule_skz (skz),
    KEY idx_schule_schultyp (schultyp_id),
    CONSTRAINT fk_schule_einrichtung FOREIGN KEY (id) REFERENCES einrichtung (id) ON DELETE CASCADE,
    CONSTRAINT fk_schule_schultyp FOREIGN KEY (schultyp_id) REFERENCES schultyp (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- schulstufe_von / schulstufe_bis: Schulstufen, in denen der Zweig angeboten wird (z. B. 9 bis 13).
-- Sind sie NULL, steht in der Schulliste nichts dazu; das Frontend nimmt dann Standardwerte je Schultyp.
CREATE TABLE IF NOT EXISTS zweig (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    schule_id      BIGINT       NOT NULL,
    bezeichnung    VARCHAR(200) NOT NULL,
    schulstufe_von TINYINT      NULL,
    schulstufe_bis TINYINT      NULL,
    PRIMARY KEY (id),
    UNIQUE KEY uk_zweig_schule_bezeichnung (schule_id, bezeichnung),
    CONSTRAINT fk_zweig_schule FOREIGN KEY (schule_id) REFERENCES schule (id) ON DELETE CASCADE,
    CONSTRAINT ck_zweig_schulstufen CHECK (
        (schulstufe_von IS NULL OR schulstufe_von BETWEEN 1 AND 13)
        AND (schulstufe_bis IS NULL OR schulstufe_bis BETWEEN 1 AND 13)
        AND (schulstufe_von IS NULL OR schulstufe_bis IS NULL OR schulstufe_von <= schulstufe_bis))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- reihenfolge: Reihenfolge wie in der Schulliste (0 = erstes Themengebiet). Das erste ist im Frontend bei den
-- Kenntnissen vorausgewählt, deshalb muss die Reihenfolge erhalten bleiben.
CREATE TABLE IF NOT EXISTS zweig_thema (
    zweig_id    BIGINT      NOT NULL,
    reihenfolge TINYINT     NOT NULL,
    thema       VARCHAR(20) NOT NULL,
    PRIMARY KEY (zweig_id, reihenfolge),
    UNIQUE KEY uk_zweig_thema (zweig_id, thema),
    KEY idx_zweig_thema_thema (thema),
    CONSTRAINT fk_zweig_thema_zweig FOREIGN KEY (zweig_id) REFERENCES zweig (id) ON DELETE CASCADE,
    CONSTRAINT fk_zweig_thema_thema FOREIGN KEY (thema) REFERENCES thema (schluessel)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
