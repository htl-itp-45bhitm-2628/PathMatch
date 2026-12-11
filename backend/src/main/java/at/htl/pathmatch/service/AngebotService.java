package at.htl.pathmatch.service;

import at.htl.pathmatch.dto.AngebotDto;
import at.htl.pathmatch.repository.AngebotRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;

import java.util.List;
import java.util.Optional;

/**
 * Lesezugriff auf Angebote. {@code @Transactional}, weil Kenntnisse, Hinweise und Fakten erst beim Umwandeln in
 * DTOs nachgeladen werden und dafür die Datenbank-Sitzung noch offen sein muss.
 */
@ApplicationScoped
public class AngebotService {

    @Inject
    AngebotRepository angebote;

    @Transactional
    public List<AngebotDto> suche(String text, String art, String fachbereich) {
        return angebote.suche(text, art, fachbereich).stream().map(AngebotDto::von).toList();
    }

    @Transactional
    public Optional<AngebotDto> findeNachKennung(String kennung) {
        return Optional.ofNullable(angebote.findByKennung(kennung)).map(AngebotDto::von);
    }

    @Transactional
    public List<String> arten() {
        return angebote.alleArten();
    }

    @Transactional
    public List<String> fachbereiche() {
        return angebote.alleFachbereiche();
    }
}
