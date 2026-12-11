package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Angebot;
import at.htl.pathmatch.entity.Fakt;
import at.htl.pathmatch.entity.Hinweis;
import at.htl.pathmatch.entity.HinweisArt;
import at.htl.pathmatch.entity.Kenntnis;

import java.math.BigDecimal;
import java.time.LocalDate;
import java.util.List;
import java.util.Objects;

/**
 * Ein Angebot, wie es die REST-API ausgibt. {@code id} ist die Kennung des Angebots (z. B. "fhooe-se").
 * Die Koordinaten gehören zum Ort des Angebots; das Frontend rechnet daraus die Entfernung zum Standort der Nutzerin.
 */
public record AngebotDto(
        String id,
        String titel,
        String untertitel,
        String art,
        String fachbereich,
        String anbieter,
        String plz,
        String ort,
        String bundesland,
        BigDecimal breitengrad,
        BigDecimal laengengrad,
        LocalDate aktualisiertAm,
        Integer matchBasis,
        List<String> kenntnisse,
        List<String> gruende,
        List<String> erfuellt,
        List<String> fehlt,
        List<FaktDto> fakten,
        String bewerbung) {

    /** Eine Zeile "Bezeichnung: Wert". */
    public record FaktDto(String bezeichnung, String wert) {
        static FaktDto von(Fakt fakt) {
            return new FaktDto(fakt.bezeichnung, fakt.wert);
        }
    }

    public static AngebotDto von(Angebot a) {
        return new AngebotDto(
                a.kennung,
                a.titel,
                a.untertitel,
                a.angebotsart.name,
                a.fachbereich.name,
                a.anbieter.name,
                a.ort.plz,
                a.ort.name,
                a.ort.bundesland.name,
                a.ort.breitengrad,
                a.ort.laengengrad,
                a.aktualisiertAm,
                a.matchBasis,
                a.kenntnisse.stream().filter(Objects::nonNull).map(k -> k.name).toList(),
                texte(a, HinweisArt.GRUND),
                texte(a, HinweisArt.ERFUELLT),
                texte(a, HinweisArt.FEHLT),
                a.fakten.stream().filter(Objects::nonNull).map(FaktDto::von).toList(),
                a.bewerbung);
    }

    // Die Hinweise stehen in einer Liste; hier werden sie nach Art getrennt, die Reihenfolge bleibt
    private static List<String> texte(Angebot a, HinweisArt art) {
        return a.hinweise.stream().filter(Objects::nonNull).filter(h -> h.art == art).map(h -> h.text).toList();
    }
}
