package at.htl.pathmatch.resource;

import at.htl.pathmatch.dto.AngebotDto;
import at.htl.pathmatch.service.AngebotService;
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
 * Angebote (Studium, Lehre, Praktikum, Job) für das Frontend.
 *
 * <pre>
 * GET /api/angebote                        alle Angebote
 * GET /api/angebote?q=linz                 Suche in Titel, Anbieter und Ort
 * GET /api/angebote?art=Job                nur eine Art (Studium, Lehre, Praktikum, Job)
 * GET /api/angebote?fachbereich=Technik    nur ein Fachbereich
 * GET /api/angebote/arten                  Liste der Arten
 * GET /api/angebote/fachbereiche           Liste der Fachbereiche
 * GET /api/angebote/fhooe-se               ein Angebot (Kennung)
 * </pre>
 */
@Path("/api/angebote")
@Produces(MediaType.APPLICATION_JSON)
public class AngebotResource {

    @Inject
    AngebotService service;

    @GET
    public List<AngebotDto> liste(@QueryParam("q") String text, @QueryParam("art") String art,
                                  @QueryParam("fachbereich") String fachbereich) {
        return service.suche(text, art, fachbereich);
    }

    @GET
    @Path("/arten")
    public List<String> arten() {
        return service.arten();
    }

    @GET
    @Path("/fachbereiche")
    public List<String> fachbereiche() {
        return service.fachbereiche();
    }

    @GET
    @Path("/{kennung}")
    public AngebotDto eines(@PathParam("kennung") String kennung) {
        return service.findeNachKennung(kennung)
                .orElseThrow(() -> new NotFoundException("Kein Angebot mit der Kennung " + kennung));
    }
}
