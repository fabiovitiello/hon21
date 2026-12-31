package it.targhe;

import java.io.IOException;
import java.net.HttpURLConnection;
import java.net.Proxy;
import java.net.URL;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.SecureRandom;
import java.util.Base64;
import java.util.regex.Matcher;
import java.util.regex.Pattern;

/** Impulso a un relè di rete (Shelly, Tasmota...). La durata la conta il relè. */
public final class Rele {
    public static final String INVIATO = "comando inviato";
    private static final long INTERVALLO = 30000;
    private Long ultimo;

    /** Un solo tentativo: un secondo impulso potrebbe fermare o richiudere il cancello. */
    public synchronized String apri(String url, String utente, String password) {
        long adesso = System.nanoTime() / 1000000;
        if (ultimo != null && adesso - ultimo < INTERVALLO) return "non inviato: comando appena dato";
        ultimo = adesso;
        try {
            HttpURLConnection c = chiama(url, null);
            int codice = c.getResponseCode();
            String sfida = c.getHeaderField("WWW-Authenticate");
            c.disconnect();
            if (codice == 401 && sfida != null && !utente.isEmpty()) {
                // Con 401 il relè non ha eseguito nulla: si può ripetere con la password.
                c = chiama(url, autorizza(sfida, new URL(url), utente, password));
                codice = c.getResponseCode();
                c.disconnect();
            }
            return codice == 200 ? INVIATO : "errore: il relè risponde " + codice;
        } catch (Exception e) {
            return "errore: il relè non risponde";
        }
    }

    private static HttpURLConnection chiama(String url, String auth) throws IOException {
        HttpURLConnection c = (HttpURLConnection) new URL(url).openConnection(Proxy.NO_PROXY);
        c.setConnectTimeout(3000);
        c.setReadTimeout(3000);
        c.setInstanceFollowRedirects(false);
        // Con una connessione riusata il sistema potrebbe ripetere la richiesta da solo.
        c.setRequestProperty("Connection", "close");
        c.setUseCaches(false);
        if (auth != null) c.setRequestProperty("Authorization", auth);
        return c;
    }

    static String autorizza(String sfida, URL url, String utente, String password) throws Exception {
        if (!sfida.toLowerCase().startsWith("digest"))
            return "Basic " + Base64.getEncoder().encodeToString((utente + ":" + password).getBytes(StandardCharsets.UTF_8));
        String realm = campo(sfida, "realm"), nonce = campo(sfida, "nonce"), alg = campo(sfida, "algorithm");
        if (alg.isEmpty()) alg = "MD5";
        String uri = url.getFile(), cnonce = Long.toHexString(new SecureRandom().nextLong());
        String ha1 = hash(alg, utente + ":" + realm + ":" + password), ha2 = hash(alg, "GET:" + uri);
        boolean qop = !campo(sfida, "qop").isEmpty();
        String r = hash(alg, ha1 + ":" + nonce + (qop ? ":00000001:" + cnonce + ":auth" : "") + ":" + ha2);
        return "Digest username=\"" + utente + "\", realm=\"" + realm + "\", nonce=\"" + nonce + "\", uri=\"" + uri
                + "\", algorithm=" + alg + ", response=\"" + r + "\""
                + (qop ? ", qop=auth, nc=00000001, cnonce=\"" + cnonce + "\"" : "");
    }

    private static String campo(String sfida, String nome) {
        Matcher m = Pattern.compile("\\b" + nome + "=(?:\"([^\"]*)\"|([^\\s,]+))", Pattern.CASE_INSENSITIVE).matcher(sfida);
        return !m.find() ? "" : m.group(1) != null ? m.group(1) : m.group(2);
    }

    private static String hash(String alg, String s) throws Exception {
        StringBuilder r = new StringBuilder();
        for (byte b : MessageDigest.getInstance(alg).digest(s.getBytes(StandardCharsets.UTF_8)))
            r.append(String.format("%02x", b));
        return r.toString();
    }
}
