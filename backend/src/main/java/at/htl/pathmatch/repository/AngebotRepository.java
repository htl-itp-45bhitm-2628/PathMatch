package at.htl.pathmatch.repository;

import at.htl.pathmatch.entity.Angebot;
import io.quarkus.hibernate.orm.panache.PanacheRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.persistence.TypedQuery;

import java.util.ArrayList;
import java.util.List;
import java.util.Locale;

@ApplicationScoped
public class AngebotRepository implements PanacheRepository<Angebot> {

    // Art, Fachbereich, Anbieter, Ort und Bundesland werden gleich mitgeladen (eine Abfrage statt vier pro Angebot)
    private static final String SELECT = "select a from Angebot a join fetch a.angebotsart t join fetch a.fachbereich f "
            + "join fetch a.anbieter p join fetch a.ort o join fetch o.bundesland ";

    public Angebot findByKennung(String kennung) {
        return getEntityManager().createQuery(SELECT + "where a.kennung = :kennung", Angebot.class)
                .setParameter("kennung", kennung)
                .getResultStream().findFirst().orElse(null);
    }

    /**
     * Sucht Angebote, sortiert nach Titel.
     *
     * @param text        optional: Suchtext, trifft auf Titel, Anbieter oder Ort (Groß-/Kleinschreibung egal)
     * @param art         optional: genaue Art, z. B. "Job"
     * @param fachbereich optional: genauer Fachbereich, z. B. "Informatik"
     */
    public List<Angebot> suche(String text, String art, String fachbereich) {
        boolean mitText = text != null && !text.isBlank();
        boolean mitArt = art != null && !art.isBlank();
        boolean mitFachbereich = fachbereich != null && !fachbereich.isBlank();

        List<String> bedingungen = new ArrayList<>();
        if (mitText) {
            bedingungen.add("(lower(a.titel) like :text or lower(p.name) like :text or lower(o.name) like :text)");
        }
        if (mitArt) {
            bedingungen.add("t.name = :art");
        }
        if (mitFachbereich) {
            bedingungen.add("f.name = :fachbereich");
        }
        String where = bedingungen.isEmpty() ? "" : "where " + String.join(" and ", bedingungen) + " ";
        TypedQuery<Angebot> query = getEntityManager().createQuery(SELECT + where + "order by a.titel", Angebot.class);
        if (mitText) {
            // % und _ sind Platzhalter in LIKE und werden deshalb aus der Eingabe entfernt
            String bereinigt = text.trim().toLowerCase(Locale.ROOT).replace("%", "").replace("_", "");
            query.setParameter("text", "%" + bereinigt + "%");
        }
        if (mitArt) {
            query.setParameter("art", art.trim());
        }
        if (mitFachbereich) {
            query.setParameter("fachbereich", fachbereich.trim());
        }
        return query.getResultList();
    }

    public List<String> alleArten() {
        return getEntityManager().createQuery("select t.name from Angebotsart t order by t.id", String.class)
                .getResultList();
    }

    public List<String> alleFachbereiche() {
        return getEntityManager().createQuery("select f.name from Fachbereich f order by f.name", String.class)
                .getResultList();
    }
}
