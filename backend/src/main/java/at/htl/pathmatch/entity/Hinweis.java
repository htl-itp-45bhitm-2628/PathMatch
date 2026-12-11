package at.htl.pathmatch.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Embeddable;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;

/** Ein Kurztext zu einem Angebot (Tabelle {@code angebot_hinweis}), siehe {@link HinweisArt}. */
@Embeddable
public class Hinweis {

    @Enumerated(EnumType.STRING)
    @Column(name = "art", nullable = false)
    public HinweisArt art;

    @Column(name = "text", nullable = false)
    public String text;
}
