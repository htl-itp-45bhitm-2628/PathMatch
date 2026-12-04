package at.htl.pathmatch.entity;

/** Abschluss eines Studiums (Spalte {@code studium.abschluss}). Master und Doktorat sind nicht gespeichert. */
public enum Abschluss {
    BACHELOR,
    DIPLOM;

    /**
     * Name, wie ihn das Frontend anzeigt: Diplomstudien enden auf " (Diplom)", daran trennt das Frontend
     * Diplom- und Bachelorstudien. Bachelorstudien bleiben unverändert.
     */
    public String anzeigename(String bezeichnung) {
        return this == DIPLOM ? bezeichnung + " (Diplom)" : bezeichnung;
    }
}
