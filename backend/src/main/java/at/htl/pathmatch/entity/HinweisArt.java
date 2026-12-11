package at.htl.pathmatch.entity;

/** Wofür ein Hinweis bei einem Angebot steht (Spalte {@code angebot_hinweis.art}). */
public enum HinweisArt {
    /** Warum das Angebot passt. */
    GRUND,
    /** Eine Anforderung, die erfüllt ist. */
    ERFUELLT,
    /** Eine Anforderung, die noch fehlt. */
    FEHLT
}
