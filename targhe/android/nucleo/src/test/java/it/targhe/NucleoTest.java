package it.targhe;

import static org.junit.Assert.*;

import com.sun.net.httpserver.HttpServer;
import java.net.InetSocketAddress;
import java.net.URL;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.Collections;
import java.util.List;
import org.junit.Test;

public class NucleoTest {
    private static final LocalDate OGGI = LocalDate.of(2030, 5, 10);

    private static Voce voce(String targa, String stato, String scadenza) {
        return Regole.valida(targa, "Rossi", "", stato, scadenza);
    }

    @Test public void controllo() {
        List<Voce> a = List.of(voce("ab 123-cd", "", "2030-05-10"), voce("ZZ999ZZ", "bloccata", ""));
        assertEquals("autorizzata", Regole.controlla("AB123CD", a, OGGI).esito());
        assertEquals("scaduta", Regole.controlla("AB123CD", a, OGGI.plusDays(1)).esito());
        assertEquals("bloccata", Regole.controlla("ZZ999ZZ", a, OGGI).esito());
        Regole.Controllo simile = Regole.controlla("AB128CD", a, OGGI);
        assertEquals("sconosciuta", simile.esito());
        assertEquals("AB123CD", simile.simileA());
    }

    @Test public void regole() {
        assertFalse(Regole.unErrore("AB123CD", "AB123CD"));
        assertTrue(Regole.unErrore("AB123CD", "AB12CD"));
        assertFalse(Regole.unErrore("AB123CD", "AB132CD"));
        assertEquals("AB123CD", Regole.correggiItaliana("AB1Z3CD"));
        assertEquals("AB023CD", Regole.correggiItaliana("ABO23C0"));
        assertEquals("5AU5341", Regole.correggiItaliana("5AU5341"));
        assertThrows(IllegalArgumentException.class, () -> voce("A1", "", ""));
        assertThrows(IllegalArgumentException.class, () -> voce("AB123CD", "boh", ""));
        assertThrows(IllegalArgumentException.class, () -> voce("AB123CD", "", "10/05/2030"));
    }

    @Test public void conferma() {
        Conferma c = new Conferma();
        assertFalse(c.aggiungi("AB123CD", 0, true));
        assertFalse(c.aggiungi("AB123CD", 1000, true));
        assertTrue(c.aggiungi("AB123CD", 2000, true));
        for (int t = 3; t < 120; t++) assertFalse(c.aggiungi("AB123CD", t * 1000, true));
        for (int t = 120; t < 124; t++) assertFalse(c.aggiungi("AB128CD", t * 1000, false));
        for (int t = 400; t < 420; t += 4) assertFalse(c.aggiungi("ZZ999ZZ", t * 1000, false));
        c.aggiungi("AB123CD", 500000, true);
        c.aggiungi("AB123CD", 501000, true);
        assertTrue(c.aggiungi("AB123CD", 502000, true));
    }

    @Test public void csv() {
        List<Voce> a = List.of(Regole.valida("AB123CD", "Niccolò; figlio", "nota \"x\"\ndue righe", "", "2030-01-02"));
        assertEquals(a, Csv.leggi(Csv.scrivi(a)));
        assertEquals("Bianchi", Csv.leggi("Targa,Nome\nEF456GH,Bianchi").get(0).nome());
        assertThrows(IllegalArgumentException.class, () -> Csv.leggi("nome\nx\n"));
        String errore = assertThrows(IllegalArgumentException.class, () -> Csv.leggi("targa\nGG111GG\nX\n")).getMessage();
        assertTrue(errore, errore.startsWith("Riga 3"));
    }

    @Test public void rele() throws Exception {
        List<String> impulsi = Collections.synchronizedList(new ArrayList<>());
        int[] codice = {200};
        HttpServer s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
        s.createContext("/", e -> {
            String auth = e.getRequestHeaders().getFirst("Authorization");
            int r = codice[0];
            if (r == 200 && (auth == null || !auth.contains("username=\"admin\""))) {
                e.getResponseHeaders().add("WWW-Authenticate",
                        "Digest qop=\"auth\", realm=\"shelly\", nonce=\"1\", algorithm=SHA-256");
                r = 401;
            } else {
                impulsi.add(e.getRequestURI().toString());
            }
            e.sendResponseHeaders(r, -1);
            e.close();
        });
        s.start();
        try {
            String url = "http://127.0.0.1:" + s.getAddress().getPort() + "/rpc/Switch.Set?id=0&on=true&toggle_after=1";
            Rele rele = new Rele();
            assertEquals(Rele.INVIATO, rele.apri(url, "admin", "x"));
            assertTrue(rele.apri(url, "admin", "x").contains("appena dato"));
            assertEquals(List.of("/rpc/Switch.Set?id=0&on=true&toggle_after=1"), impulsi);
            assertEquals("errore: il relè risponde 401", new Rele().apri(url, "", ""));
            codice[0] = 500;
            assertEquals("errore: il relè risponde 500", new Rele().apri(url, "admin", "x"));
        } finally {
            s.stop(0);
        }
        assertEquals("errore: il relè non risponde", new Rele().apri("http://127.0.0.1:1/", "", ""));
    }

    /** Valore calcolato a parte con la formula di RFC 7616, senza qop. */
    @Test public void digest() throws Exception {
        String a = Rele.autorizza("Digest realm=\"r\", nonce=\"n\"", new URL("http://h/p?q=1"), "u", "p");
        assertTrue(a, a.contains("uri=\"/p?q=1\"") && a.contains("response=\"37f733d4fb75c8bda2e6bd8f1e482acf\""));
    }
}
