-- Sichten (Views) zum Nachschauen, z. B. in phpMyAdmin. Das Backend nutzt sie nicht.
-- Die Hochschulen stehen in derselben Tabelle wie die Schulen (schule, mit kategorie = 'HOCHSCHULE'),
-- ihre Studien in der Tabelle zweig. Diese Sichten zeigen nur die Hochschulen bzw. nur deren Studien.

CREATE OR REPLACE VIEW hochschulen AS
SELECT id, skz AS hochschul_id, name, schultyp AS hochschultyp, strasse, plz, ort, telefon, email, webseite
FROM schule
WHERE kategorie = 'HOCHSCHULE';

CREATE OR REPLACE VIEW hochschul_studien AS
SELECT s.skz AS hochschul_id,
       s.name AS hochschule,
       z.id AS zweig_id,
       z.bezeichnung AS studium,
       CASE WHEN z.bezeichnung LIKE '%(Diplom)' THEN 'Diplom' ELSE 'Bachelor' END AS abschluss,
       (SELECT GROUP_CONCAT(t.thema ORDER BY t.reihenfolge SEPARATOR ', ')
          FROM zweig_thema t WHERE t.zweig_id = z.id) AS themen
FROM zweig z
JOIN schule s ON s.id = z.schule_id
WHERE s.kategorie = 'HOCHSCHULE';
