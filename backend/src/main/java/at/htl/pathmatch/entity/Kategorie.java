package at.htl.pathmatch.entity;

import java.util.Locale;
import java.util.Optional;

/**
 * Art der Bildungseinrichtung. Bestimmt, in welcher Tabelle die Einrichtung steht:
 * <ul>
 *   <li>{@link #SCHULE}: Tabelle {@code schule} (mit Schulkennzahl, Zweigen und Schulstufen)</li>
 *   <li>{@link #HOCHSCHULE}: Tabelle {@code hochschule} (Universitäten, Fachhochschulen und Pädagogische
 *       Hochschulen, mit Kennung "HS…" und Studien statt Zweigen)</li>
 * </ul>
 * In der Datenbank gibt es dafür keine Spalte. Sie ergibt sich aus der Tabelle; die API gibt sie als Feld
 * {@code kategorie} aus, und {@code ?kategorie=…} wählt eine der beiden Tabellen.
 */
public enum Kategorie {
    SCHULE,
    HOCHSCHULE;

    /**
     * Liest einen Wert aus einem Query-Parameter, Groß-/Kleinschreibung egal ("hochschule", "HOCHSCHULE").
     * Leer oder unbekannt: {@link Optional#empty()}.
     */
    public static Optional<Kategorie> parse(String text) {
        if (text == null || text.isBlank()) {
            return Optional.empty();
        }
        try {
            return Optional.of(valueOf(text.trim().toUpperCase(Locale.ROOT)));
        } catch (IllegalArgumentException e) {
            return Optional.empty();
        }
    }
}
