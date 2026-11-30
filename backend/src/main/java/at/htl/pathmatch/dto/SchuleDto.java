package at.htl.pathmatch.dto;

import at.htl.pathmatch.entity.Schule;

import java.util.List;

/** Eine Schule samt Zweigen, wie sie die REST-API ausgibt. */
public record SchuleDto(
        String skz,
        String name,
        String schultyp,
        String strasse,
        String plz,
        String ort,
        String telefon,
        String fax,
        String email,
        String webseite,
        List<ZweigDto> zweige) {

    public static SchuleDto von(Schule schule) {
        return new SchuleDto(
                schule.skz,
                schule.name,
                schule.schultyp,
                schule.strasse,
                schule.plz,
                schule.ort,
                schule.telefon,
                schule.fax,
                schule.email,
                schule.webseite,
                schule.zweige.stream().map(ZweigDto::von).toList());
    }
}
