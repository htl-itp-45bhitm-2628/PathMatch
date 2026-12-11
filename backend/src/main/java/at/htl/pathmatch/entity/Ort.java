package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.FetchType;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.JoinColumn;
import jakarta.persistence.ManyToOne;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

import java.math.BigDecimal;

/** Ein Ort mit Postleitzahl (Tabelle {@code ort}). Eine PLZ kann mehrere Ortsnamen haben. */
@Entity
@Table(name = "ort")
@BatchSize(size = 100)
public class Ort extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(name = "plz", nullable = false)
    public String plz;

    @Column(name = "name", nullable = false)
    public String name;

    @ManyToOne(fetch = FetchType.LAZY, optional = false)
    @JoinColumn(name = "bundesland_id", nullable = false)
    public Bundesland bundesland;

    /** Koordinaten in Grad für Entfernungen. Leer, wenn sie nicht gebraucht werden (aktuell nur bei Orten von Angeboten). */
    @Column(name = "breitengrad")
    public BigDecimal breitengrad;

    @Column(name = "laengengrad")
    public BigDecimal laengengrad;
}
