package it.targhe;

import java.time.LocalDate;
import java.time.format.DateTimeParseException;
import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Locale;

/** Stesse regole della versione per computer (archivio.py e riconoscitore.py). */
public final class Regole {
    private Regole() {}

    public record Controllo(String esito, String nome, String simileA) {}

    public static String normalizza(String s) {
        return s == null ? "" : s.toUpperCase(Locale.ROOT).replaceAll("[^A-Z0-9]", "");
    }

    /** Vero se differiscono di un solo carattere (cambiato, perso o aggiunto). */
    public static boolean unErrore(String a, String b) {
        if (a.equals(b)) return false;
        if (a.length() == b.length()) {
            int diversi = 0;
            for (int i = 0; i < a.length(); i++) if (a.charAt(i) != b.charAt(i)) diversi++;
            return diversi == 1;
        }
        String corta = a.length() < b.length() ? a : b, lunga = corta == a ? b : a;
        if (lunga.length() - corta.length() != 1) return false;
        for (int i = 0; i < lunga.length(); i++)
            if ((lunga.substring(0, i) + lunga.substring(i + 1)).equals(corta)) return true;
        return false;
    }

    private static String cambia(String s, String da, String a) {
        StringBuilder r = new StringBuilder(s);
        for (int i = 0; i < r.length(); i++) {
            int k = da.indexOf(r.charAt(i));
            if (k >= 0) r.setCharAt(i, a.charAt(k));
        }
        return r.toString();
    }

    /** Corregge lettere e cifre scambiate, solo se ne esce una targa italiana valida. */
    public static String correggiItaliana(String t) {
        if (t.length() != 7) return t;
        String c = cambia(t.substring(0, 2), "08526", "DBSZG")
                + cambia(t.substring(2, 5), "OQDIZSGB", "00012568")
                + cambia(t.substring(5), "08526", "DBSZG");
        return c.matches("[A-HJ-NPR-TV-Z]{2}\\d{3}[A-HJ-NPR-TV-Z]{2}") ? c : t;
    }

    /** Controlla e sistema i dati; lancia IllegalArgumentException con il motivo. */
    public static Voce valida(String targa, String nome, String note, String stato, String scadenza) {
        targa = normalizza(targa);
        stato = stato == null || stato.isBlank() ? "autorizzata" : stato.trim().toLowerCase(Locale.ROOT);
        scadenza = scadenza == null ? "" : scadenza.trim();
        if (targa.length() < 4 || targa.length() > 10)
            throw new IllegalArgumentException("La targa deve avere da 4 a 10 lettere o cifre");
        if (!stato.equals("autorizzata") && !stato.equals("bloccata"))
            throw new IllegalArgumentException("Stato non valido: " + stato);
        if (!scadenza.isEmpty()) {
            try {
                scadenza = LocalDate.parse(scadenza).toString();
            } catch (DateTimeParseException e) {
                throw new IllegalArgumentException("La scadenza va scritta come AAAA-MM-GG");
            }
        }
        return new Voce(targa, nome == null ? "" : nome.trim(), note == null ? "" : note.trim(), stato, scadenza);
    }

    /** Solo la corrispondenza esatta può autorizzare; una targa quasi uguale viene segnalata. */
    public static Controllo controlla(String targa, Collection<Voce> archivio, LocalDate oggi) {
        List<String> simili = new ArrayList<>();
        for (Voce v : archivio) {
            if (v.targa().equals(targa)) {
                boolean scaduta = v.stato().equals("autorizzata") && !v.scadenza().isEmpty()
                        && v.scadenza().compareTo(oggi.toString()) < 0;
                return new Controllo(scaduta ? "scaduta" : v.stato(), v.nome(), "");
            }
            if (unErrore(v.targa(), targa)) simili.add(v.targa());
        }
        return new Controllo("sconosciuta", "", String.join(", ", simili));
    }
}
