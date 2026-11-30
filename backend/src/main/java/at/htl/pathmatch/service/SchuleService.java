package at.htl.pathmatch.service;

import at.htl.pathmatch.dto.SchuleDto;
import at.htl.pathmatch.entity.Schule;
import at.htl.pathmatch.repository.SchuleRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;

import java.util.List;
import java.util.Optional;

/**
 * Lesezugriff auf die Schulliste. {@code @Transactional}, weil die Zweige und Themen erst beim
 * Umwandeln in DTOs nachgeladen werden und dafür die Datenbank-Sitzung noch offen sein muss.
 */
@ApplicationScoped
public class SchuleService {

    @Inject
    SchuleRepository repository;

    @Transactional
    public List<SchuleDto> suche(String text, String schultyp) {
        return repository.suche(text, schultyp).stream().map(SchuleDto::von).toList();
    }

    @Transactional
    public Optional<SchuleDto> findeNachSkz(String skz) {
        Schule schule = repository.findBySkz(skz);
        return Optional.ofNullable(schule).map(SchuleDto::von);
    }

    @Transactional
    public List<String> schultypen() {
        return repository.alleSchultypen();
    }
}
