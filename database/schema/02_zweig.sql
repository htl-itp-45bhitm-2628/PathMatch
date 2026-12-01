-- Tabelle: zweig
-- Ausbildungszweige (Fachrichtungen) einer Schule, z. B. "Informatik – Smart Cyber Systems".
-- Bei Hochschulen steht hier ein Studium (Bachelor oder Diplom), z. B. "Informatik" an der JKU Linz.
-- schulstufe_von / schulstufe_bis: Schulstufen, in denen der Zweig angeboten wird (z. B. 9 bis 13).
-- Sind sie NULL, steht in der Schulliste nichts dazu; das Frontend nimmt dann Standardwerte je Schultyp.
-- Bei Hochschul-Studien sind sie immer NULL (Studien haben Semester, keine Schulstufen).

CREATE TABLE IF NOT EXISTS zweig (
    id             BIGINT       NOT NULL AUTO_INCREMENT,
    schule_id      BIGINT       NOT NULL,
    bezeichnung    VARCHAR(200) NOT NULL,
    schulstufe_von TINYINT      NULL,
    schulstufe_bis TINYINT      NULL,
    PRIMARY KEY (id),
    KEY idx_zweig_schule (schule_id),
    CONSTRAINT fk_zweig_schule FOREIGN KEY (schule_id) REFERENCES schule (id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
