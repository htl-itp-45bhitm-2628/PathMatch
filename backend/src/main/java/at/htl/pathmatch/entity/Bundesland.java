package at.htl.pathmatch.entity;

import io.quarkus.hibernate.orm.panache.PanacheEntityBase;
import jakarta.persistence.Column;
import jakarta.persistence.Entity;
import jakarta.persistence.Id;
import jakarta.persistence.Table;
import org.hibernate.annotations.BatchSize;

/** Ein Bundesland (Tabelle {@code bundesland}). Die id ist die Ziffer aus der Schulkennzahl (4 = Oberösterreich). */
@Entity
@Table(name = "bundesland")
@BatchSize(size = 20)
public class Bundesland extends PanacheEntityBase {

    @Id
    @Column(name = "id")
    public Integer id;

    @Column(name = "name", nullable = false, unique = true)
    public String name;
}
