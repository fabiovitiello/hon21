package it.targhe;

import ai.onnxruntime.OnnxJavaType;
import ai.onnxruntime.OnnxTensor;
import ai.onnxruntime.OrtEnvironment;
import ai.onnxruntime.OrtException;
import ai.onnxruntime.OrtSession;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.FloatBuffer;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;

/** Trova le targhe e le legge, con gli stessi modelli e passaggi di fast-alpr. */
public final class Riconoscitore {
    private static final int LATO = 384, OCR_L = 128, OCR_A = 64, ITALIA = 32;
    private static final float SOGLIA = 0.4f;
    private static final String ALFABETO = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ_";
    private static final String[] PAESI = ("Albania,Andorra,Argentina,Armenia,Australia,Austria,Azerbaijan,Bahrain,"
            + "Belarus,Belgium,Bosnia and Herzegovina,Brazil,Bulgaria,Cambodia,Canada,Croatia,Cyprus,Czech Republic,"
            + "Denmark,Estonia,Finland,France,Georgia,Germany,Gibraltar,Greece,Guernsey,Hungary,Iceland,Indonesia,"
            + "Ireland,Israel,Italy,Latvia,Liechtenstein,Lithuania,Luxembourg,Malaysia,Malta,Mexico,Moldova,Monaco,"
            + "Montenegro,Netherlands,New Zealand,North Macedonia,Norway,Poland,Portugal,Qatar,Romania,San Marino,"
            + "Serbia,Singapore,Slovakia,Slovenia,Spain,Sweden,Switzerland,Thailand,Turkey,United States,Ukraine,"
            + "United Kingdom,Vietnam,Unknown").split(",");

    private final OrtEnvironment env = OrtEnvironment.getEnvironment();
    private final OrtSession rileva, leggi;

    public Riconoscitore(byte[] modelloRileva, byte[] modelloLeggi) throws OrtException {
        try (OrtSession.SessionOptions o = new OrtSession.SessionOptions()) {
            // Due thread, senza attesa attiva: sul telefono risparmia batteria e calore.
            o.setIntraOpNumThreads(2);
            o.addConfigEntry("session.intra_op.allow_spinning", "0");
            rileva = env.createSession(modelloRileva, o);
            leggi = env.createSession(modelloLeggi, o);
        }
    }

    /** pixel: immagine ARGB, larga l e alta a. */
    public synchronized List<Lettura> leggi(int[] pixel, int l, int a) throws OrtException {
        float r = Math.min((float) LATO / a, (float) LATO / l);
        int nl = Math.round(l * r), na = Math.round(a * r);
        float dl = (LATO - nl) / 2f, da = (LATO - na) / 2f;
        int sx = Math.round(dl - 0.1f), su = Math.round(da - 0.1f), n = LATO * LATO;
        float[] rgb = ridimensiona(pixel, l, 0, 0, l, a, nl, na);
        FloatBuffer in = ByteBuffer.allocateDirect(n * 3 * 4).order(ByteOrder.nativeOrder()).asFloatBuffer();
        for (int i = 0; i < n * 3; i++) in.put(i, 114 / 255f);
        for (int y = 0; y < na; y++)
            for (int x = 0; x < nl; x++)
                for (int c = 0; c < 3; c++)
                    in.put(c * n + (y + su) * LATO + x + sx, Math.round(rgb[(y * nl + x) * 3 + c]) / 255f);

        List<Lettura> letture = new ArrayList<>();
        try (OnnxTensor t = OnnxTensor.createTensor(env, in, new long[] {1, 3, LATO, LATO});
             OrtSession.Result esito = rileva.run(Map.of("images", t))) {
            for (float[] p : (float[][]) esito.get(0).getValue()) {
                if (p[6] < SOGLIA) continue;
                int x1 = Math.max((int) ((p[1] - dl) / r), 0), y1 = Math.max((int) ((p[2] - da) / r), 0);
                int x2 = Math.min((int) ((p[3] - dl) / r), l), y2 = Math.min((int) ((p[4] - da) / r), a);
                if (x2 - x1 < 2 || y2 - y1 < 2) continue;
                Lettura letta = leggiTarga(pixel, l, x1, y1, x2, y2);
                if (letta != null) letture.add(letta);
            }
        }
        return letture;
    }

    private Lettura leggiTarga(int[] pixel, int l, int x1, int y1, int x2, int y2) throws OrtException {
        float[] rgb = ridimensiona(pixel, l, x1, y1, x2 - x1, y2 - y1, OCR_L, OCR_A);
        ByteBuffer in = ByteBuffer.allocateDirect(rgb.length).order(ByteOrder.nativeOrder());
        for (int i = 0; i < rgb.length; i++) in.put(i, (byte) Math.round(rgb[i]));
        try (OnnxTensor t = OnnxTensor.createTensor(env, in, new long[] {1, OCR_A, OCR_L, 3}, OnnxJavaType.UINT8);
             OrtSession.Result esito = leggi.run(Map.of("input", t))) {
            StringBuilder testo = new StringBuilder();
            float minima = 1;
            for (float[] p : ((float[][][]) esito.get("plate").get().getValue())[0]) {
                int k = massimo(p);
                if (k == ALFABETO.length() - 1) continue;
                testo.append(ALFABETO.charAt(k));
                minima = Math.min(minima, p[k]);
            }
            if (testo.length() < 4) return null;
            int paese = massimo(((float[][]) esito.get("region").get().getValue())[0]);
            String targa = testo.toString();
            if (paese == ITALIA) targa = Regole.correggiItaliana(targa);
            return new Lettura(targa, minima, PAESI[paese], x1, y1, x2, y2);
        }
    }

    private static int massimo(float[] v) {
        int k = 0;
        for (int i = 1; i < v.length; i++) if (v[i] > v[k]) k = i;
        return k;
    }

    /** Ritaglio (x0, y0, l, a) ridotto a nl x na in modo bilineare, come cv2.INTER_LINEAR. RGB 0-255. */
    private static float[] ridimensiona(int[] pixel, int passo, int x0, int y0, int l, int a, int nl, int na) {
        float[] r = new float[nl * na * 3];
        for (int y = 0; y < na; y++) {
            float fy = Math.min(Math.max((y + 0.5f) * a / na - 0.5f, 0), a - 1);
            int ya = (int) fy, yb = Math.min(ya + 1, a - 1);
            fy -= ya;
            for (int x = 0; x < nl; x++) {
                float fx = Math.min(Math.max((x + 0.5f) * l / nl - 0.5f, 0), l - 1);
                int xa = (int) fx, xb = Math.min(xa + 1, l - 1);
                fx -= xa;
                int p = pixel[(y0 + ya) * passo + x0 + xa], q = pixel[(y0 + ya) * passo + x0 + xb];
                int s = pixel[(y0 + yb) * passo + x0 + xa], t = pixel[(y0 + yb) * passo + x0 + xb];
                for (int c = 0; c < 3; c++) {
                    int b = 16 - 8 * c;
                    float su = ((p >> b) & 255) * (1 - fx) + ((q >> b) & 255) * fx;
                    float giu = ((s >> b) & 255) * (1 - fx) + ((t >> b) & 255) * fx;
                    r[(y * nl + x) * 3 + c] = su * (1 - fy) + giu * fy;
                }
            }
        }
        return r;
    }
}
