package at.htl.pathmatch.resource;

import at.htl.pathmatch.dto.SchuleDto;
import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.service.SchuleService;
import jakarta.inject.Inject;
import jakarta.ws.rs.BadRequestException;
import jakarta.ws.rs.GET;
import jakarta.ws.rs.NotFoundException;
import jakarta.ws.rs.Path;
import jakarta.ws.rs.PathParam;
import jakarta.ws.rs.Produces;
import jakarta.ws.rs.QueryParam;
import jakarta.ws.rs.core.MediaType;

import java.util.List;

/**
 * Schulliste (Schulen und Hochschulen) für das Frontend.
 *
 * <pre>
 * GET /api/schulen                         alle Schulen und Hochschulen mit Zweigen bzw. Studien
 * GET /api/schulen?kategorie=schule        nur Schulen
 * GET /api/schulen?kategorie=hochschule    nur Hochschulen (gleich wie GET /api/hochschulen)
 * GET /api/schulen?q=leonding              Suche in Name und Ort
 * GET /api/schulen?schultyp=Technische     nur ein Schultyp
 * GET /api/schulen/schultypen              Liste aller Schultypen (auch mit ?kategorie=…)
 * GET /api/schulen/410427                  eine Schule (Schulkennzahl) oder Hochschule (z. B. HS402)
 * </pre>
 */
@Path("/api/schulen")
@Produces(MediaType.APPLICATION_JSON)
public class SchuleResource {

    @Inject
    SchuleService service;

    @GET
    public List<SchuleDto> liste(@QueryParam("q") String text,
                                 @QueryParam("schultyp") String schultyp,
                                 @QueryParam("kategorie") String kategorie) {
        return service.suche(text, schultyp, kategorieOderNull(kategorie));
    }

    @GET
    @Path("/schultypen")
    public List<String> schultypen(@QueryParam("kategorie") String kategorie) {
        return service.typen(kategorieOderNull(kategorie));
    }

    @GET
    @Path("/{skz}")
    public SchuleDto eine(@PathParam("skz") String skz) {
        return service.findeNachKennung(skz)
                .orElseThrow(() -> new NotFoundException("Keine Schule oder Hochschule mit der Kennung " + skz));
    }

    /** Leer = keine Einschränkung, unbekannter Wert = 400 (statt still alles zu liefern). */
    static Kategorie kategorieOderNull(String text) {
        if (text == null || text.isBlank()) {
            return null;
        }
        return Kategorie.parse(text).orElseThrow(() ->
                new BadRequestException("Unbekannte Kategorie '" + text + "'. Erlaubt: schule, hochschule"));
    }
}
