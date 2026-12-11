package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.CollectionTable;
import jakarta.persistence.Column;
import jakarta.persistence.ElementCollection;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.JoinTable;
import jakarta.persistence.ManyToMany;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OrderColumn;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;

/**
 * Ein Angebot: Studium, Lehre, Praktikum oder Job (Tabelle {@code angebot}).
 * Beispiel: "Praktikum Backend-Entwicklung" bei einer Firma in Linz.
 */
@Entity
@Table(name = "angebot")
public class Angebot extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    /** Eindeutiger Kurzname, z. B. "fhooe-se". Das Frontend merkt sich damit die Favoriten. */
    @Column(name = "kennung", nullable = false, unique = true)
    public String kennung;

    @Column(name = "titel", nullable = false)
    public String titel;

    /** Steht neben dem Titel, z. B. "Bachelor (BSc)" oder "Teilzeit, 20 h". Kann leer sein. */
    @Column(name = "untertitel")
    public String untertitel;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "angebotsart_id", nullable = false)
    public Angebotsart angebotsart;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "fachbereich_id", nullable = false)
    public Fachbereich fachbereich;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "anbieter_id", nullable = false)
    public Anbieter anbieter;

    /** Wo das Angebot stattfindet. */
    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "ort_id", nullable = false)
    public Ort ort;

    @Column(name = "aktualisiert_am", nullable = false)
    public LocalDate aktualisiertAm;

    /** Demo-Übereinstimmung in Prozent für die Beispiel-Schülerin. Entfällt, wenn das Matching im Backend fertig ist. */
    @Column(name = "match_basis", nullable = false)
    public Integer matchBasis;

    @Column(name = "bewerbung")
    public String bewerbung;

    /** Passende Kenntnisse in der Reihenfolge der Liste (Tabelle {@code angebot_kenntnis}). */
    @ManyToMany(fetch = FetchType.LAZY)
    @JoinTable(name = "angebot_kenntnis",
            joinColumns = @JoinColumn(name = "angebot_id"),
            inverseJoinColumns = @JoinColumn(name = "kenntnis_id"))
    @OrderColumn(name = "reihenfolge")
    @BatchSize(size = 100)
    public List<Kenntnis> kenntnisse = new ArrayList<>();

    /** Gründe, erfüllte und fehlende Anforderungen in der Reihenfolge der Liste (Tabelle {@code angebot_hinweis}). */
    @ElementCollection(fetch = FetchType.LAZY)
    @CollectionTable(name = "angebot_hinweis", joinColumns = @JoinColumn(name = "angebot_id"))
    @OrderColumn(name = "reihenfolge")
    @BatchSize(size = 100)
    public List<Hinweis> hinweise = new ArrayList<>();

    /** Fakten wie "Dauer: 6 Semester" (Tabelle {@code angebot_fakt}). */
    @ElementCollection(fetch = FetchType.LAZY)
    @CollectionTable(name = "angebot_fakt", joinColumns = @JoinColumn(name = "angebot_id"))
    @OrderColumn(name = "reihenfolge")
    @BatchSize(size = 100)
    public List<Fakt> fakten = new ArrayList<>();
}
