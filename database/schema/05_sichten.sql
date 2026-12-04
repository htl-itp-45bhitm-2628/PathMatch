-- Sicht (View) zum Nachschauen, z. B. in phpMyAdmin. Das Backend nutzt sie nicht.
-- Zeigt alle Schulen und Hochschulen in einer Liste, mit Typ, Ort und Bundesland
-- (die Daten stehen sonst auf mehrere Tabellen verteilt).

CREATE OR REPLACE VIEW einrichtung_uebersicht AS
SELECT e.id, 'SCHULE' AS art, s.skz AS kennung, e.name, t.name AS typ,
       e.strasse, o.plz, o.name AS ort, b.name AS bundesland, e.telefon, e.email, e.webseite
FROM einrichtung e
JOIN schule s ON s.id = e.id
JOIN schultyp t ON t.id = s.schultyp_id
LEFT JOIN ort o ON o.id = e.ort_id
LEFT JOIN bundesland b ON b.id = o.bundesland_id
UNION ALL
SELECT e.id, 'HOCHSCHULE' AS art, h.kennung, e.name, t.name AS typ,
       e.strasse, o.plz, o.name AS ort, b.name AS bundesland, e.telefon, e.email, e.webseite
FROM einrichtung e
JOIN hochschule h ON h.id = e.id
JOIN hochschultyp t ON t.id = h.hochschultyp_id
LEFT JOIN ort o ON o.id = e.ort_id
LEFT JOIN bundesland b ON b.id = o.bundesland_id;
