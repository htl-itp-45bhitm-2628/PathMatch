package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.GeneratedValue;
import jakarta.persistence.GenerationType;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

/** Fachbereich eines Angebots, z. B. "Informatik" oder "Technik" (Tabelle {@code fachbereich}). */
@Entity
@Table(name = "fachbereich")
@BatchSize(size = 50)
public class Fachbereich extends PanacheEntityBase {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    public Long id;

    @Column(name = "name", nullable = false, unique = true)
    public String name;
}
