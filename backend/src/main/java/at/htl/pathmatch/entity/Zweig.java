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
import jakarta.persistence.ManyToOne;
import jakarta.persistence.OrderColumn;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.util.ArrayList;
import java.util.List;

/**
 * Ein Zweig (Fachrichtung) einer Schule (Tabelle {@code zweig}),
 * z. B. "Informatik – Smart Cyber Systems" an der HTL Leonding.
 * Bei einer Hochschule ist es ein Studium, z. B. "Informatik" an der JKU Linz
 * (Diplomstudien enden auf "(Diplom)", alle anderen sind Bachelorstudien; Schulstufen sind leer).
 */
@Entity
@Table(name = "zweig")
public class Zweig extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "schule_id", nullable = false)
    public Schule schule;

    @Column(name = "bezeichnung", nullable = false)
    public String bezeichnung;

    /** Erste Schulstufe, in der der Zweig angeboten wird (z. B. 9). Kann leer sein. */
    @Column(name = "schulstufe_von")
    public Integer schulstufeVon;

    /** Letzte Schulstufe, in der der Zweig angeboten wird (z. B. 13). Kann leer sein. */
    @Column(name = "schulstufe_bis")
    public Integer schulstufeBis;

    /**
     * Themengebiete (Schlüssel wie im Frontend: prog, design, tech, biz, sci, lang) – Tabelle {@code zweig_thema}.
     * Die Reihenfolge zählt (Spalte {@code reihenfolge}): Das erste Themengebiet ist im Frontend vorausgewählt.
     */
    @ElementCollection(fetch = FetchType.LAZY)
    @CollectionTable(name = "zweig_thema", joinColumns = @JoinColumn(name = "zweig_id"))
    @OrderColumn(name = "reihenfolge")
    @Column(name = "thema", nullable = false)
    @BatchSize(size = 100)
    public List<String> themen = new ArrayList<>();
}
