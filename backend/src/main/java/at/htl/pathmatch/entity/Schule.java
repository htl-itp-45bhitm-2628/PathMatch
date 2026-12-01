package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.OneToMany;
import jakarta.persistence.OrderBy;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.util.ArrayList;
import java.util.List;

/**
 * Eine Schule oder Hochschule aus der Schulliste (Tabelle {@code schule}).
 * Die Schulkennzahl (SKZ) ist die amtliche, eindeutige Nummer der Schule. Hochschulen haben keine;
 * sie bekommen eine eigene eindeutige ID nach dem Muster "HS" + Bundesland + laufende Nummer (z. B. HS402).
 */
@Entity
@Table(name = "schule")
public class Schule extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(name = "skz", nullable = false, unique = true)
    public String skz;

    /** Schule oder Hochschule. Bei Hochschulen sind die {@link #zweige} Studien (Bachelor/Diplom). */
    @Enumerated(EnumType.STRING)
    @Column(name = "kategorie", nullable = false)
    public Kategorie kategorie = Kategorie.SCHULE;

    @Column(name = "name", nullable = false)
    public String name;

    @Column(name = "schultyp")
    public String schultyp;

    @Column(name = "strasse")
    public String strasse;

    @Column(name = "plz")
    public String plz;

    @Column(name = "ort")
    public String ort;

    @Column(name = "telefon")
    public String telefon;

    @Column(name = "fax")
    public String fax;

    @Column(name = "email")
    public String email;

    @Column(name = "webseite")
    public String webseite;

    /** Zweige (Fachrichtungen) dieser Schule bzw. Studien einer Hochschule. Manche haben keine. */
    @OneToMany(mappedBy = "schule")
    @OrderBy("id")
    @BatchSize(size = 100) // lädt die Zweige mehrerer Schulen mit einer Abfrage (statt eine pro Schule)
    public List<Zweig> zweige = new ArrayList<>();
}
