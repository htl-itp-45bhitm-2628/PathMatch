package at.htl.pathmatch.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;

/** Eine Zeile "Bezeichnung: Wert" zu einem Angebot, z. B. "Dauer: 6 Semester" (Tabelle {@code angebot_fakt}). */
@Embeddable
public class Fakt {

    @Column(name = "bezeichnung", nullable = false)
    public String bezeichnung;

    @Column(name = "wert", nullable = false)
    public String wert;
}
