package at.htl.pathmatch.service;

import io.quarkus.narayana.jta.QuarkusTransaction;
import io.quarkus.runtime.StartupEvent;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.enterprise.event.Observes;
import jakarta.inject.Inject;
import jakarta.persistence.EntityManager;
import org.jboss.logging.Logger;

/**
 * Prüft beim Start, ob die Datenbank zum Backend passt, und schreibt das Ergebnis ins Log.
 *
 * <p>Die SQL-Skripte aus {@code database/} laufen nur beim allerersten Start des MySQL-Containers. Wer die
 * Datenbank vor einer Änderung der Tabellen angelegt hat (zuletzt: Aufteilung in {@code einrichtung},
 * {@code schule}, {@code hochschule}, {@code angebot}, ...), hat noch die alte Struktur; dann liefert {@code /api/schulen} nur
 * Fehler und das Frontend weicht auf die XML-Dateien aus. Diese Prüfung macht das beim Start sichtbar, statt dass
 * es erst beim ersten Aufruf auffällt. Sie hält den Start nicht an.
 */
@ApplicationScoped
public class DatenbankCheck {

    private static final Logger LOG = Logger.getLogger(DatenbankCheck.class);
    private static final String LOESUNG =
            "Datenbank neu aufbauen (löscht ihre Daten): im Projektordner ./reset-database.sh ausführen "
            + "(oder: docker compose --profile full down -v && ./start-containers.sh).";

    @Inject
    EntityManager em;

    void beimStart(@Observes StartupEvent event) {
        long[] anzahl;
        try {
            // Eigene Transaktion: schlägt die Abfrage fehl, wird nur sie zurückgerollt, der Start läuft weiter
            anzahl = QuarkusTransaction.requiringNew().call(() -> new long[] {
                    zaehle("SELECT COUNT(*) FROM schule"),
                    zaehle("SELECT COUNT(*) FROM hochschule"),
                    zaehle("SELECT COUNT(*) FROM angebot")});
        } catch (RuntimeException e) {
            LOG.errorf("Datenbank passt nicht zum Backend: %s%n"
                    + "Wahrscheinlich stammt die Datenbank noch aus einer älteren Version (Tabellen fehlen oder "
                    + "haben andere Spalten) oder MySQL läuft nicht (./start-containers.sh). %s", ursache(e), LOESUNG);
            return;
        }
        if (anzahl[1] == 0) {
            LOG.warnf("Datenbank enthält %d Schulen, aber keine Hochschulen. %s", anzahl[0], LOESUNG);
        } else if (anzahl[2] == 0) {
            LOG.warnf("Datenbank enthält %d Schulen und %d Hochschulen, aber keine Angebote. %s", anzahl[0], anzahl[1], LOESUNG);
        } else {
            LOG.infof("Datenbank: %d Schulen, %d Hochschulen und %d Angebote.", anzahl[0], anzahl[1], anzahl[2]);
        }
    }

    private long zaehle(String sql) {
        return ((Number) em.createNativeQuery(sql).getSingleResult()).longValue();
    }

    /** Die eigentliche Fehlermeldung (z. B. "Unknown column 'kategorie'") steckt meist ganz unten in der Kette. */
    private static String ursache(Throwable e) {
        Throwable t = e;
        while (t.getCause() != null && t.getCause() != t) {
            t = t.getCause();
        }
        return t.getMessage() != null ? t.getMessage() : t.toString();
    }
}
