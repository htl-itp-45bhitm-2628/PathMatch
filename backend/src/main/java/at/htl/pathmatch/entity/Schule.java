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
 * Eine Schule (Tabelle {@code schule}, Name und Adresse stehen in {@link Einrichtung}).
 * Die Schulkennzahl (SKZ) ist die amtliche, eindeutige Nummer der Schule.
 */
@Entity
@Table(name = "schule")
public class Schule extends Einrichtung {

    @Column(name = "skz", nullable = false, unique = true)
    public String skz;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "schultyp_id", nullable = false)
    public Schultyp schultyp;

    /** Zweige (Fachrichtungen) dieser Schule. Manche Schulen haben keine. */
    @OneToMany(mappedBy = "schule")
    @OrderBy("id")
    @BatchSize(size = 100) // lädt die Zweige mehrerer Schulen mit einer Abfrage (statt eine pro Schule)
    public List<Zweig> zweige = new ArrayList<>();
}
