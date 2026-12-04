package at.htl.pathmatch.repository;

import at.htl.pathmatch.entity.Hochschule;
import io.quarkus.hibernate.orm.panache.PanacheRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.TypedQuery;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

@ApplicationScoped
public class HochschuleRepository implements PanacheRepository<Hochschule> {

    // Typ, Ort und Bundesland werden gleich mitgeladen (eine Abfrage statt eine pro Hochschule)
    private static final String SELECT = "select h from Hochschule h join fetch h.hochschultyp t "
            + "left join fetch h.ort o left join fetch o.bundesland ";

    public Hochschule findByKennung(String kennung) {
        return getEntityManager().createQuery(SELECT + "where h.kennung = :kennung", Hochschule.class)
                .setParameter("kennung", kennung)
                .getResultStream().findFirst().orElse(null);
    }

    /**
     * Sucht Hochschulen, sortiert nach Name.
     *
     * @param text          optional: Suchtext, trifft auf Name oder Ort (Groß-/Kleinschreibung egal)
     * @param hochschultyp  optional: genauer Typ, z. B. "Fachhochschule"
     */
    public List<Hochschule> suche(String text, String hochschultyp) {
        List<String> bedingungen = new ArrayList<>();
        if (text != null && !text.isBlank()) {
            bedingungen.add("(lower(h.name) like :text or lower(o.name) like :text)");
        }
        if (hochschultyp != null && !hochschultyp.isBlank()) {
            bedingungen.add("t.name = :typ");
        }
        String where = bedingungen.isEmpty() ? "" : "where " + String.join(" and ", bedingungen) + " ";
        TypedQuery<Hochschule> query = getEntityManager().createQuery(SELECT + where + "order by h.name", Hochschule.class);
        if (text != null && !text.isBlank()) {
            String bereinigt = text.trim().toLowerCase(Locale.ROOT).replace("%", "").replace("_", "");
            query.setParameter("text", "%" + bereinigt + "%");
        }
        if (hochschultyp != null && !hochschultyp.isBlank()) {
            query.setParameter("typ", hochschultyp.trim());
        }
        return query.getResultList();
    }

    /** Alle Hochschultypen (für ein Filter-Dropdown), alphabetisch. */
    public List<String> alleHochschultypen() {
        return getEntityManager().createQuery("select t.name from Hochschultyp t order by t.name", String.class)
                .getResultList();
    }
}
