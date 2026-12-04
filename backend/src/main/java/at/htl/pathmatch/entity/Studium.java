package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.CollectionTable;
import jakarta.persistence.Column;
import jakarta.persistence.ElementCollection;
import jakarta.persistence.Entity;
import jakarta.persistence.EnumType;
import jakarta.persistence.Enumerated;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OrderColumn;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.util.ArrayList;
import java.util.List;

/**
 * Ein Bachelor- oder Diplomstudium einer Hochschule (Tabelle {@code studium}),
 * z. B. "Informatik" an der JKU Linz. Studien haben Semester, keine Schulstufen.
 */
@Entity
@Table(name = "studium")
public class Studium extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "hochschule_id", nullable = false)
    public Hochschule hochschule;

    @Column(name = "bezeichnung", nullable = false)
    public String bezeichnung;

    @Enumerated(EnumType.STRING)
    @Column(name = "abschluss", nullable = false)
    public Abschluss abschluss = Abschluss.BACHELOR;

    /** Themengebiete wie bei {@link Zweig#themen} – Tabelle {@code studium_thema}. */
    @ElementCollection(fetch = FetchType.LAZY)
    @CollectionTable(name = "studium_thema", joinColumns = @JoinColumn(name = "studium_id"))
    @OrderColumn(name = "reihenfolge")
    @Column(name = "thema", nullable = false)
    @BatchSize(size = 100)
    public List<String> themen = new ArrayList<>();
}
