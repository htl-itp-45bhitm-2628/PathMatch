package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Einrichtung;
import at.htl.pathmatch.entity.Hochschule;
import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.entity.Schule;

import java.util.List;

/**
 * Eine Schule oder Hochschule samt Zweigen bzw. Studien, wie sie die REST-API ausgibt.
 * {@code skz} ist bei Schulen die Schulkennzahl, bei Hochschulen die Hochschul-Kennung (z. B. HS402).
 * {@code schultyp} ist bei Hochschulen der Hochschultyp (z. B. Fachhochschule).
 */
public record SchuleDto(
        String skz,
        Kategorie kategorie,
        String name,
        String schultyp,
        String strasse,
        String plz,
        String ort,
        String bundesland,
        String telefon,
        String fax,
        String email,
        String webseite,
        List<ZweigDto> zweige) {

    public static SchuleDto von(Schule schule) {
        return von(schule, schule.skz, Kategorie.SCHULE, schule.schultyp.name,
                schule.zweige.stream().map(ZweigDto::von).toList());
    }

    public static SchuleDto von(Hochschule hochschule) {
        return von(hochschule, hochschule.kennung, Kategorie.HOCHSCHULE, hochschule.hochschultyp.name,
                hochschule.studien.stream().map(ZweigDto::von).toList());
    }

    private static SchuleDto von(Einrichtung e, String kennung, Kategorie kategorie, String typ, List<ZweigDto> zweige) {
        return new SchuleDto(
                kennung,
                kategorie,
                e.name,
                typ,
                e.strasse,
                e.ort != null ? e.ort.plz : null,
                e.ort != null ? e.ort.name : null,
                e.ort != null ? e.ort.bundesland.name : null,
                e.telefon,
                e.fax,
                e.email,
                e.webseite,
                zweige);
    }
}
