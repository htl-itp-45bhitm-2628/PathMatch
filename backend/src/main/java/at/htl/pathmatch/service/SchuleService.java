package at.htl.pathmatch.service;

import at.htl.pathmatch.dto.SchuleDto;
import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.entity.Schule;
import at.htl.pathmatch.repository.SchuleRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;

import java.util.List;
import java.util.Optional;

/**
 * Lesezugriff auf die Schulliste (Schulen und Hochschulen). {@code @Transactional}, weil die Zweige und Themen
 * erst beim Umwandeln in DTOs nachgeladen werden und dafür die Datenbank-Sitzung noch offen sein muss.
 */
@ApplicationScoped
public class SchuleService {

    @Inject
    SchuleRepository repository;

    /** @param kategorie null = Schulen und Hochschulen */
    @Transactional
    public List<SchuleDto> suche(String text, String schultyp, Kategorie kategorie) {
        return repository.suche(text, schultyp, kategorie).stream().map(SchuleDto::von).toList();
    }

    @Transactional
    public Optional<SchuleDto> findeNachSkz(String skz) {
        Schule schule = repository.findBySkz(skz);
        return Optional.ofNullable(schule).map(SchuleDto::von);
    }

    /** @param kategorie null = Schultypen aller Einträge */
    @Transactional
    public List<String> schultypen(Kategorie kategorie) {
        return repository.alleSchultypen(kategorie);
    }
}
