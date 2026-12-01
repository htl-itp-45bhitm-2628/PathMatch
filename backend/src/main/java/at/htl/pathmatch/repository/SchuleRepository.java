package at.htl.pathmatch.repository;

import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.entity.Schule;
import io.quarkus.hibernate.orm.panache.PanacheRepository;
import io.quarkus.panache.common.Sort;
import jakarta.enterprise.context.ApplicationScoped;

import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Locale;
import java.util.Map;

@ApplicationScoped
public class SchuleRepository implements PanacheRepository<Schule> {

    public Schule findBySkz(String skz) {
        return find("skz", skz).firstResult();
    }

    /**
     * Sucht Schulen und Hochschulen, sortiert nach Name.
     *
     * @param text      optional: Suchtext, trifft auf Name oder Ort (Groß-/Kleinschreibung egal)
     * @param schultyp  optional: genauer Schultyp, z. B. "Technische" oder "Fachhochschule"
     * @param kategorie optional: nur Schulen oder nur Hochschulen (null = beide)
     */
    public List<Schule> suche(String text, String schultyp, Kategorie kategorie) {
        List<String> bedingungen = new ArrayList<>();
        Map<String, Object> parameter = new HashMap<>();

        if (text != null && !text.isBlank()) {
            // % und _ sind Platzhalter in LIKE und werden deshalb aus der Eingabe entfernt
            String bereinigt = text.trim().toLowerCase(Locale.ROOT).replace("%", "").replace("_", "");
            bedingungen.add("(lower(name) like :text or lower(ort) like :text)");
            parameter.put("text", "%" + bereinigt + "%");
        }
        if (schultyp != null && !schultyp.isBlank()) {
            bedingungen.add("schultyp = :schultyp");
            parameter.put("schultyp", schultyp.trim());
        }
        if (kategorie != null) {
            bedingungen.add("kategorie = :kategorie");
            parameter.put("kategorie", kategorie);
        }

        Sort nachName = Sort.by("name");
        if (bedingungen.isEmpty()) {
            return listAll(nachName);
        }
        return list(String.join(" and ", bedingungen), nachName, parameter);
    }

    /**
     * Alle vorkommenden Schultypen (für ein Filter-Dropdown), alphabetisch.
     *
     * @param kategorie optional: nur die Typen der Schulen bzw. Hochschulen (null = alle)
     */
    public List<String> alleSchultypen(Kategorie kategorie) {
        String jpql = "select distinct s.schultyp from Schule s where s.schultyp is not null"
                + (kategorie != null ? " and s.kategorie = :kategorie" : "")
                + " order by s.schultyp";
        var query = getEntityManager().createQuery(jpql, String.class);
        if (kategorie != null) {
            query.setParameter("kategorie", kategorie);
        }
        return query.getResultList();
    }
}
