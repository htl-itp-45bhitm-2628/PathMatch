package at.htl.pathmatch.repository;

import at.htl.pathmatch.entity.Schule;
import io.quarkus.hibernate.orm.panache.PanacheRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.TypedQuery;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

@ApplicationScoped
public class SchuleRepository implements PanacheRepository<Schule> {

    // Typ, Ort und Bundesland werden gleich mitgeladen (eine Abfrage statt eine pro Schule)
    private static final String SELECT = "select s from Schule s join fetch s.schultyp t "
            + "left join fetch s.ort o left join fetch o.bundesland ";

    public Schule findBySkz(String skz) {
        return getEntityManager().createQuery(SELECT + "where s.skz = :skz", Schule.class)
                .setParameter("skz", skz)
                .getResultStream().findFirst().orElse(null);
    }

    /**
     * Sucht Schulen, sortiert nach Name.
     *
     * @param text     optional: Suchtext, trifft auf Name oder Ort (Groß-/Kleinschreibung egal)
     * @param schultyp optional: genauer Schultyp, z. B. "Technische"
     */
    public List<Schule> suche(String text, String schultyp) {
        List<String> bedingungen = new ArrayList<>();
        if (text != null && !text.isBlank()) {
            bedingungen.add("(lower(s.name) like :text or lower(o.name) like :text)");
        }
        if (schultyp != null && !schultyp.isBlank()) {
            bedingungen.add("t.name = :schultyp");
        }
        String where = bedingungen.isEmpty() ? "" : "where " + String.join(" and ", bedingungen) + " ";
        TypedQuery<Schule> query = getEntityManager().createQuery(SELECT + where + "order by s.name", Schule.class);
        if (text != null && !text.isBlank()) {
            // % und _ sind Platzhalter in LIKE und werden deshalb aus der Eingabe entfernt
            String bereinigt = text.trim().toLowerCase(Locale.ROOT).replace("%", "").replace("_", "");
            query.setParameter("text", "%" + bereinigt + "%");
        }
        if (schultyp != null && !schultyp.isBlank()) {
            query.setParameter("schultyp", schultyp.trim());
        }
        return query.getResultList();
    }

    /** Alle Schultypen (für ein Filter-Dropdown), alphabetisch. */
    public List<String> alleSchultypen() {
        return getEntityManager().createQuery("select t.name from Schultyp t order by t.name", String.class)
                .getResultList();
    }
}
