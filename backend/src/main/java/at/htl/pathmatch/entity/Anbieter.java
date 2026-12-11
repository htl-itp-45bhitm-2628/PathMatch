package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

/** Hochschule oder Firma, die ein Angebot macht (Tabelle {@code anbieter}). */
@Entity
@Table(name = "anbieter")
@BatchSize(size = 50)
public class Anbieter extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(name = "name", nullable = false, unique = true)
    public String name;
}
