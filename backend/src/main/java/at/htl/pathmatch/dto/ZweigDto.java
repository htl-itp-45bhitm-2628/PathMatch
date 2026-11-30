package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Zweig;

import java.util.List;

/** Ein Zweig, wie ihn die REST-API ausgibt. */
public record ZweigDto(Long id, String bezeichnung, Integer schulstufeVon, Integer schulstufeBis, List<String> themen) {

    public static ZweigDto von(Zweig zweig) {
        return new ZweigDto(
                zweig.id,
                zweig.bezeichnung,
                zweig.schulstufeVon,
                zweig.schulstufeBis,
                zweig.themen.stream().sorted().toList());
    }
}
