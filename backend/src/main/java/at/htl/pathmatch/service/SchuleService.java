package at.htl.pathmatch.service;

import at.htl.pathmatch.dto.SchuleDto;
import at.htl.pathmatch.entity.Kategorie;
import at.htl.pathmatch.repository.HochschuleRepository;
import at.htl.pathmatch.repository.SchuleRepository;
import jakarta.enterprise.context.ApplicationScoped;
import jakarta.inject.Inject;
import jakarta.transaction.Transactional;

import java.text.Collator;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Locale;
import java.util.Optional;
import java.util.TreeSet;

/**
 * Lesezugriff auf Schulen und Hochschulen. {@code @Transactional}, weil die Zweige, Studien und Themen
 * erst beim Umwandeln in DTOs nachgeladen werden und dafür die Datenbank-Sitzung noch offen sein muss.
 */
@ApplicationScoped
public class SchuleService {

    @Inject
    SchuleRepository schulen;

    @Inject
    HochschuleRepository hochschulen;

    /**
     * @param typ       Schultyp bzw. Hochschultyp
     * @param kategorie null = Schulen und Hochschulen (zusammen nach Name sortiert)
     */
    @Transactional
    public List<SchuleDto> suche(String text, String typ, Kategorie kategorie) {
        List<SchuleDto> ergebnis = new ArrayList<>();
        if (kategorie == null || kategorie == Kategorie.SCHULE) {
            schulen.suche(text, typ).forEach(s -> ergebnis.add(SchuleDto.von(s)));
        }
        if (kategorie == null || kategorie == Kategorie.HOCHSCHULE) {
            hochschulen.suche(text, typ).forEach(h -> ergebnis.add(SchuleDto.von(h)));
        }
        if (kategorie == null) {
            // Die Datenbank sortiert jede Tabelle für sich, hier wird beides zusammen sortiert
            ergebnis.sort(Comparator.comparing(SchuleDto::name, Collator.getInstance(Locale.GERMAN)));
        }
        return ergebnis;
    }

    /** Schule über die Schulkennzahl oder Hochschule über die Kennung (z. B. HS402). */
    @Transactional
    public Optional<SchuleDto> findeNachKennung(String kennung) {
        return Optional.ofNullable(schulen.findBySkz(kennung)).map(SchuleDto::von)
                .or(() -> findeHochschule(kennung));
    }

    @Transactional
    public Optional<SchuleDto> findeHochschule(String kennung) {
        return Optional.ofNullable(hochschulen.findByKennung(kennung)).map(SchuleDto::von);
    }

    /** @param kategorie null = Schultypen und Hochschultypen */
    @Transactional
    public List<String> typen(Kategorie kategorie) {
        TreeSet<String> typen = new TreeSet<>(Collator.getInstance(Locale.GERMAN));
        if (kategorie == null || kategorie == Kategorie.SCHULE) {
            typen.addAll(schulen.alleSchultypen());
        }
        if (kategorie == null || kategorie == Kategorie.HOCHSCHULE) {
            typen.addAll(hochschulen.alleHochschultypen());
        }
        return List.copyOf(typen);
    }
}
