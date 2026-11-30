package at.htl.pathmatch.resource;

import at.htl.pathmatch.dto.SchuleDto;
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
 * Schulliste für das Frontend.
 *
 * <pre>
 * GET /api/schulen                       alle Schulen mit Zweigen
 * GET /api/schulen?q=leonding            Suche in Name und Ort
 * GET /api/schulen?schultyp=Technische   nur ein Schultyp
 * GET /api/schulen/schultypen            Liste aller Schultypen
 * GET /api/schulen/410427                eine Schule (Schulkennzahl)
 * </pre>
 */
@Path("/api/schulen")
@Produces(MediaType.APPLICATION_JSON)
public class SchuleResource {

    @Inject
    SchuleService service;

    @GET
    public List<SchuleDto> liste(@QueryParam("q") String text, @QueryParam("schultyp") String schultyp) {
        return service.suche(text, schultyp);
    }

    @GET
    @Path("/schultypen")
    public List<String> schultypen() {
        return service.schultypen();
    }

    @GET
    @Path("/{skz}")
    public SchuleDto eine(@PathParam("skz") String skz) {
        return service.findeNachSkz(skz)
                .orElseThrow(() -> new NotFoundException("Keine Schule mit der Schulkennzahl " + skz));
    }
}
