package at.htl.pathmatch.resource;

import at.htl.pathmatch.dto.SchuleDto;
import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.service.SchuleService;
import jakarta.inject.Inject;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;

import java.util.List;

/**
 * Hochschulen (Universitäten, Privatuniversitäten, Fachhochschulen, Pädagogische Hochschulen) mit ihren Studien.
 * Kurzform für {@code /api/schulen?kategorie=hochschule}; die Daten liegen in denselben Tabellen.
 *
 * <pre>
 * GET /api/hochschulen                       alle Hochschulen mit Studien
 * GET /api/hochschulen?q=linz                Suche in Name und Ort
 * GET /api/hochschulen?schultyp=Universität  nur ein Hochschultyp
 * GET /api/hochschulen/typen                 alle Hochschultypen
 * GET /api/hochschulen/HS402                 eine Hochschule (404, wenn es sie nicht gibt oder es eine Schule ist)
 * </pre>
 */
@Path("/api/hochschulen")
@Produces(MediaType.APPLICATION_JSON)
public class HochschuleResource {

    @Inject
    SchuleService service;

    @GET
    public List<SchuleDto> liste(@QueryParam("q") String text, @QueryParam("schultyp") String schultyp) {
        return service.suche(text, schultyp, Kategorie.HOCHSCHULE);
    }

    @GET
    @Path("/typen")
    public List<String> typen() {
        return service.schultypen(Kategorie.HOCHSCHULE);
    }

    @GET
    @Path("/{id}")
    public SchuleDto eine(@PathParam("id") String id) {
        return service.findeNachSkz(id)
                .filter(s -> s.kategorie() == Kategorie.HOCHSCHULE)
                .orElseThrow(() -> new NotFoundException("Keine Hochschule mit der ID " + id));
    }
}
