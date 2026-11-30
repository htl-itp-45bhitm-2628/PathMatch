package at.htl.pathmatch.repository;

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
     * Sucht Schulen, sortiert nach Name.
     *
     * @param text     optional: Suchtext, trifft auf Name oder Ort (Groß-/Kleinschreibung egal)
     * @param schultyp optional: genauer Schultyp, z. B. "Technische"
     */
    public List<Schule> suche(String text, String schultyp) {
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

        Sort nachName = Sort.by("name");
        if (bedingungen.isEmpty()) {
            return listAll(nachName);
        }
        return list(String.join(" and ", bedingungen), nachName, parameter);
    }

    /** Alle vorkommenden Schultypen (für ein Filter-Dropdown), alphabetisch. */
    public List<String> alleSchultypen() {
        return getEntityManager()
                .createQuery("select distinct s.schultyp from Schule s where s.schultyp is not null order by s.schultyp",
                        String.class)
                .getResultList();
    }
}
