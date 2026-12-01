package at.htl.pathmatch.entity;

import java.util.Locale;
import java.util.Optional;

/**
 * Art der Bildungseinrichtung (Spalte {@code schule.kategorie}).
 * <ul>
 *   <li>{@link #SCHULE}: Schulen aus {@code schulen_ooe.xml} (mit Schulkennzahl, Zweigen und Schulstufen)</li>
 *   <li>{@link #HOCHSCHULE}: Universitäten, Fachhochschulen und Pädagogische Hochschulen aus
 *       {@code hochschulen_oesterreich.xml} (ID "HS…", Studien statt Zweigen, keine Schulstufen)</li>
 * </ul>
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
