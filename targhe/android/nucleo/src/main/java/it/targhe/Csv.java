package it.targhe;

import java.util.ArrayList;
import java.util.Collection;
import java.util.List;
import java.util.Locale;

/** Stesso CSV della versione per computer: targa;nome;note;stato;scadenza */
public final class Csv {
    private Csv() {}

    private static String campo(String s) {
        return s.matches("(?s).*[;\"\r\n].*") ? '"' + s.replace("\"", "\"\"") + '"' : s;
    }

    public static String scrivi(Collection<Voce> voci) {
        StringBuilder r = new StringBuilder("\ufefftarga;nome;note;stato;scadenza\r\n");
        for (Voce v : voci)
            r.append(String.join(";", campo(v.targa()), campo(v.nome()), campo(v.note()),
                    v.stato(), v.scadenza())).append("\r\n");
        return r.toString();
    }

    /** Tutto o niente: se una riga è sbagliata lancia IllegalArgumentException. */
    public static List<Voce> leggi(String testo) {
        if (testo.startsWith("\ufeff")) testo = testo.substring(1);
        char sep = testo.split("\n", 2)[0].indexOf(';') >= 0 ? ';' : ',';
        List<List<String>> righe = righe(testo, sep);
        List<String> nomi = new ArrayList<>();
        if (!righe.isEmpty()) for (String c : righe.get(0)) nomi.add(c.trim().toLowerCase(Locale.ROOT));
        if (!nomi.contains("targa"))
            throw new IllegalArgumentException("Nella prima riga del CSV manca la colonna 'targa'");
        List<Voce> voci = new ArrayList<>();
        for (int i = 1; i < righe.size(); i++) {
            List<String> r = righe.get(i);
            String[] v = new String[5];
            String[] colonne = {"targa", "nome", "note", "stato", "scadenza"};
            for (int c = 0; c < 5; c++) {
                int k = nomi.indexOf(colonne[c]);
                v[c] = k >= 0 && k < r.size() ? r.get(k) : "";
            }
            try {
                voci.add(Regole.valida(v[0], v[1], v[2], v[3], v[4]));
            } catch (IllegalArgumentException e) {
                throw new IllegalArgumentException("Riga " + (i + 1) + ": " + e.getMessage() + ". Nessuna targa importata");
            }
        }
        return voci;
    }

    private static List<List<String>> righe(String s, char sep) {
        List<List<String>> righe = new ArrayList<>();
        List<String> riga = new ArrayList<>();
        StringBuilder c = new StringBuilder();
        boolean virgolette = false;
        for (int i = 0; i <= s.length(); i++) {
            char x = i < s.length() ? s.charAt(i) : '\n';
            if (virgolette && i < s.length()) {
                if (x != '"') c.append(x);
                else if (i + 1 < s.length() && s.charAt(i + 1) == '"') { c.append('"'); i++; }
                else virgolette = false;
            } else if (x == '"' && c.length() == 0) {
                virgolette = true;
            } else if (x == sep) {
                riga.add(c.toString());
                c.setLength(0);
            } else if (x == '\n') {
                riga.add(c.toString());
                c.setLength(0);
                if (riga.size() > 1 || !riga.get(0).isBlank()) righe.add(riga);
                riga = new ArrayList<>();
            } else if (x != '\r') {
                c.append(x);
            }
        }
        return righe;
    }
}
