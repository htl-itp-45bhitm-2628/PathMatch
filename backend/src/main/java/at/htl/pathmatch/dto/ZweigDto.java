package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Studium;
import at.htl.pathmatch.entity.Zweig;

import java.util.List;
import java.util.Objects;

/**
 * Ein Zweig einer Schule oder ein Studium einer Hochschule, wie ihn die REST-API ausgibt.
 * Themen in der gespeicherten Reihenfolge. Bei Studien sind die Schulstufen leer und {@code abschluss} gesetzt
 * (BACHELOR oder DIPLOM); bei Zweigen ist {@code abschluss} leer.
 */
public record ZweigDto(Long id, String bezeichnung, Integer schulstufeVon, Integer schulstufeBis, String abschluss,
                       List<String> themen) {

    public static ZweigDto von(Zweig zweig) {
        return new ZweigDto(zweig.id, zweig.bezeichnung, zweig.schulstufeVon, zweig.schulstufeBis, null,
                themen(zweig.themen));
    }

    /**
     * Die Bezeichnung enthält bei Diplomstudien den Zusatz " (Diplom)", damit das Frontend sie wie bisher
     * von Bachelorstudien trennen kann. In der Datenbank steht der Abschluss in einer eigenen Spalte.
     */
    public static ZweigDto von(Studium studium) {
        return new ZweigDto(studium.id, studium.abschluss.anzeigename(studium.bezeichnung), null, null,
                studium.abschluss.name(), themen(studium.themen));
    }

    // filter: hätte die Spalte reihenfolge Lücken, füllt Hibernate sie mit null auf
    private static List<String> themen(List<String> themen) {
        return themen.stream().filter(Objects::nonNull).toList();
    }
}
