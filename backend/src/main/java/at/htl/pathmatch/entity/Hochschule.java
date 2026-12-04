package at.htl.pathmatch.entity;

import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OneToMany;
import jakarta.persistence.OrderBy;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.util.ArrayList;
import java.util.List;

/**
 * Eine Hochschule: Universität, Fachhochschule oder Pädagogische Hochschule (Tabelle {@code hochschule},
 * Name und Adresse stehen in {@link Einrichtung}).
 * Hochschulen haben keine Schulkennzahl, sie bekommen eine eigene eindeutige Kennung nach dem Muster
 * "HS" + Bundesland-Ziffer + laufende Nummer (z. B. HS402).
 */
@Entity
@Table(name = "hochschule")
public class Hochschule extends Einrichtung {

    @Column(name = "kennung", nullable = false, unique = true)
    public String kennung;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "hochschultyp_id", nullable = false)
    public Hochschultyp hochschultyp;

    /** Bachelor- und Diplomstudien dieser Hochschule. Manche haben keine (z. B. nur Masterstudien). */
    @OneToMany(mappedBy = "hochschule")
    @OrderBy("id")
    @BatchSize(size = 100)
    public List<Studium> studien = new ArrayList<>();
}
