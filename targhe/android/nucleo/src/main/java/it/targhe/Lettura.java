package it.targhe;

/** Una targa letta in un'immagine. La confidenza è quella del carattere più incerto. */
public record Lettura(String targa, float confidenza, String paese, int x1, int y1, int x2, int y2) {}
