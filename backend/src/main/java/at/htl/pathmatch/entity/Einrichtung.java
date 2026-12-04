package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Inheritance;
import jakarta.persistence.InheritanceType;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;

/**
 * Oberbegriff für {@link Schule} und {@link Hochschule} (Tabelle {@code einrichtung}):
 * Name, Adresse und Kontaktdaten, die beide haben. Schule und Hochschule haben jeweils eine eigene Tabelle
 * mit derselben id (Vererbung "JOINED").
 */
@Entity
@Table(name = "einrichtung")
@Inheritance(strategy = InheritanceType.JOINED)
public abstract class Einrichtung extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(name = "name", nullable = false)
    public String name;

    @Column(name = "strasse")
    public String strasse;

    /** PLZ, Ortsname und Bundesland. Kann leer sein. */
    @ManyToOne(fetch = FetchType.LAZY)
    @JoinColumn(name = "ort_id")
    public Ort ort;

    @Column(name = "telefon")
    public String telefon;

    @Column(name = "fax")
    public String fax;

    @Column(name = "email")
    public String email;

    @Column(name = "webseite")
    public String webseite;
}
