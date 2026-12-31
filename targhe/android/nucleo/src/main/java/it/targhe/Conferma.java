package it.targhe;

import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.Map;

/** Accetta una targa dopo 3 letture uguali in 3 secondi, e una volta sola finché resta davanti. */
public final class Conferma {
    private static final int RICHIESTE = 3;
    private static final long FINESTRA = 3000, PAUSA = 60000;
    private final Map<String, ArrayDeque<Long>> letture = new HashMap<>();
    private final Map<String, Long> viste = new HashMap<>();

    public boolean aggiungi(String targa, long adesso, boolean inArchivio) {
        viste.values().removeIf(q -> adesso - q >= PAUSA);
        letture.values().forEach(c -> c.removeIf(q -> adesso - q > FINESTRA));
        letture.values().removeIf(ArrayDeque::isEmpty);
        if (viste.containsKey(targa)) {
            viste.put(targa, adesso);
            return false;
        }
        // Una targa ignota quasi uguale a una appena vista è un errore di lettura.
        if (!inArchivio && viste.keySet().stream().anyMatch(t -> Regole.unErrore(t, targa))) return false;
        ArrayDeque<Long> coda = letture.computeIfAbsent(targa, t -> new ArrayDeque<>());
        coda.add(adesso);
        if (coda.size() < RICHIESTE) return false;
        letture.remove(targa);
        viste.put(targa, adesso);
        return true;
    }
}
