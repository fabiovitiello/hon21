package it.targhe;

/** Una targa in archivio. La scadenza è AAAA-MM-GG oppure vuota. */
public record Voce(String targa, String nome, String note, String stato, String scadenza) {}
