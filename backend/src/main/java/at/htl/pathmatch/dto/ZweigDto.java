package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Zweig;

import java.util.List;
import java.util.Objects;

/** Ein Zweig (bei Hochschulen: ein Studium), wie ihn die REST-API ausgibt. Themen in der Reihenfolge aus der XML. */
public record ZweigDto(Long id, String bezeichnung, Integer schulstufeVon, Integer schulstufeBis, List<String> themen) {

    public static ZweigDto von(Zweig zweig) {
        return new ZweigDto(
                zweig.id,
                zweig.bezeichnung,
                zweig.schulstufeVon,
                zweig.schulstufeBis,
                // filter: hätte die Spalte reihenfolge Lücken, füllt Hibernate sie mit null auf
                zweig.themen.stream().filter(Objects::nonNull).toList());
    }
}
