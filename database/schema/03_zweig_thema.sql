-- Tabelle: zweig_thema
-- Themengebiete, zu denen ein Zweig passt. Ein Zweig kann mehrere haben (oder keines).
-- Erlaubte Werte (gleiche Schlüssel wie im Frontend):
--   prog = Programmieren, design = Design & Medien, tech = Elektronik & Technik, biz = Wirtschaft,
--   sci = Naturwissenschaften, lang = Sprachen
-- reihenfolge: Reihenfolge wie in der XML (0 = erstes Themengebiet). Das erste ist im Frontend bei den
--   Kenntnissen vorausgewählt, deshalb muss die Reihenfolge erhalten bleiben.

CREATE TABLE IF NOT EXISTS zweig_thema (
    zweig_id    BIGINT      NOT NULL,
    reihenfolge TINYINT     NOT NULL,
    thema       VARCHAR(20) NOT NULL,
    PRIMARY KEY (zweig_id, reihenfolge),
    UNIQUE KEY uk_zweig_thema (zweig_id, thema),
    CONSTRAINT fk_zweig_thema_zweig FOREIGN KEY (zweig_id) REFERENCES zweig (id) ON DELETE CASCADE,
    CONSTRAINT ck_zweig_thema CHECK (thema IN ('prog', 'design', 'tech', 'biz', 'sci', 'lang'))
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
