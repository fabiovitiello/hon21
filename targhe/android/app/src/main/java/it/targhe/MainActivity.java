package it.targhe;

import android.Manifest;
import android.app.AlertDialog;
import android.app.DatePickerDialog;
import android.content.SharedPreferences;
import android.content.pm.PackageManager;
import android.graphics.Bitmap;
import android.graphics.ImageDecoder;
import android.graphics.Typeface;
import android.net.Uri;
import android.os.Bundle;
import android.os.SystemClock;
import android.text.InputType;
import android.view.Gravity;
import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.Button;
import android.widget.CheckBox;
import android.widget.EditText;
import android.widget.FrameLayout;
import android.widget.ImageView;
import android.widget.LinearLayout;
import android.widget.ScrollView;
import android.widget.TextView;
import android.widget.Toast;
import androidx.activity.ComponentActivity;
import androidx.activity.result.ActivityResultLauncher;
import androidx.activity.result.contract.ActivityResultContracts;
import androidx.camera.core.AspectRatio;
import androidx.camera.core.CameraSelector;
import androidx.camera.core.ImageAnalysis;
import androidx.camera.core.ImageProxy;
import androidx.camera.core.Preview;
import androidx.camera.core.resolutionselector.AspectRatioStrategy;
import androidx.camera.core.resolutionselector.ResolutionSelector;
import androidx.camera.core.resolutionselector.ResolutionStrategy;
import androidx.camera.lifecycle.ProcessCameraProvider;
import androidx.camera.view.PreviewView;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.charset.StandardCharsets;
import java.time.LocalDate;
import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;

public class MainActivity extends ComponentActivity {
    private static final float CONFIDENZA = 0.7f;
    /** Un'auto già ferma quando parte la telecamera sembra appena arrivata: per un po' non si apre. */
    private static final long ATTESA_APERTURA = 15000;
    private static final String[] SCHEDE = {"Telecamera", "Archivio", "Passaggi", "Cancello"};
    private static final Rele RELE = new Rele();

    // Un solo thread per l'analisi, un altro per il pulsante del cancello.
    private final ExecutorService analisi = Executors.newSingleThreadExecutor();
    private final ExecutorService rete = Executors.newSingleThreadExecutor();
    private final Conferma conferma = new Conferma();
    private Archivio archivio;
    private SharedPreferences pref;
    private volatile Riconoscitore riconoscitore;
    private volatile long inizio;  // prima immagine dall'ultimo avvio della telecamera
    private volatile boolean telecameraAttiva;
    private ProcessCameraProvider camere;

    private int scheda;
    private FrameLayout contenuto;
    private final Button[] pulsanti = new Button[SCHEDE.length];
    private LinearLayout vistaTelecamera, risultato;
    private PreviewView anteprima;
    private ImageView foto;
    private Riquadri riquadri;
    private Button apri, provaFoto;

    private ActivityResultLauncher<String> chiediPermesso, scegliFoto, scegliCsv, creaCsv;

    @Override protected void onCreate(Bundle stato) {
        super.onCreate(stato);
        archivio = new Archivio(this);
        pref = getSharedPreferences("cancello", MODE_PRIVATE);
        chiediPermesso = registerForActivityResult(new ActivityResultContracts.RequestPermission(), si -> {
            if (si) avviaTelecamera();
            else pronta();
        });
        scegliFoto = registerForActivityResult(new ActivityResultContracts.GetContent(), this::provaFoto);
        scegliCsv = registerForActivityResult(new ActivityResultContracts.GetContent(), this::importa);
        creaCsv = registerForActivityResult(new ActivityResultContracts.CreateDocument("text/csv"), this::esporta);

        LinearLayout tutto = colonna();
        LinearLayout barra = new LinearLayout(this);
        for (int i = 0; i < SCHEDE.length; i++) {
            int n = i;
            Button b = new Button(this, null, android.R.attr.borderlessButtonStyle);
            b.setText(SCHEDE[i]);
            b.setAllCaps(false);
            b.setTextSize(14);
            b.setPadding(0, 0, 0, 0);
            b.setMinWidth(0);
            b.setMinimumWidth(0);
            b.setOnClickListener(v -> mostra(n));
            pulsanti[i] = b;
            barra.addView(b, new LinearLayout.LayoutParams(0, dp(52), 1));
        }
        contenuto = new FrameLayout(this);
        tutto.addView(barra);
        tutto.addView(contenuto, new LinearLayout.LayoutParams(-1, 0, 1));
        setContentView(tutto);
        creaVistaTelecamera();
        mostra(0);

        messaggio("Carico i modelli…");
        analisi.execute(() -> {
            try {
                riconoscitore = new Riconoscitore(asset("rileva.onnx"), asset("leggi.onnx"));
                sulloSchermo(() -> {
                    provaFoto.setEnabled(true);
                    pronta();
                });
            } catch (Exception | LinkageError e) {
                sulloSchermo(() -> messaggio("Modelli non caricati: " + e));
            }
        });
        if (checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED) avviaTelecamera();
        else chiediPermesso.launch(Manifest.permission.CAMERA);
    }

    @Override protected void onStart() {
        super.onStart();
        inizio = 0;
    }

    @Override protected void onDestroy() {
        super.onDestroy();
        analisi.shutdown();
        rete.shutdown();
    }

    // --- telecamera -----------------------------------------------------------

    private void creaVistaTelecamera() {
        vistaTelecamera = colonna();
        FrameLayout quadro = new FrameLayout(this);
        quadro.setBackgroundColor(0xFF000000);
        anteprima = new PreviewView(this);
        anteprima.setScaleType(PreviewView.ScaleType.FIT_CENTER);
        anteprima.setImplementationMode(PreviewView.ImplementationMode.COMPATIBLE);
        foto = new ImageView(this);
        foto.setBackgroundColor(0xFF000000);
        foto.setContentDescription("Foto con le targhe trovate");
        foto.setVisibility(View.GONE);
        riquadri = new Riquadri(this);
        quadro.addView(anteprima, new FrameLayout.LayoutParams(-1, -1));
        quadro.addView(foto, new FrameLayout.LayoutParams(-1, -1));
        quadro.addView(riquadri, new FrameLayout.LayoutParams(-1, -1));
        vistaTelecamera.addView(quadro, new LinearLayout.LayoutParams(-1, 0, 1));

        LinearLayout sotto = colonna();
        sotto.setPadding(dp(16), dp(12), dp(16), dp(12));
        risultato = colonna();
        risultato.setMinimumHeight(dp(88));
        sotto.addView(risultato);
        LinearLayout azioni = new LinearLayout(this);
        provaFoto = pulsante("Prova con una foto", () -> {
            if (foto.getVisibility() == View.VISIBLE) chiudiFoto();
            else scegliFoto.launch("image/*");
        });
        provaFoto.setEnabled(false);
        apri = pulsante("Apri cancello", this::apriAMano);
        azioni.addView(provaFoto, new LinearLayout.LayoutParams(0, -2, 1));
        azioni.addView(apri, new LinearLayout.LayoutParams(0, -2, 1));
        sotto.addView(azioni);
        vistaTelecamera.addView(sotto);
    }

    private void avviaTelecamera() {
        var futuro = ProcessCameraProvider.getInstance(this);
        futuro.addListener(() -> {
            try {
                camere = futuro.get();
                ResolutionSelector formato = new ResolutionSelector.Builder()
                        .setAspectRatioStrategy(AspectRatioStrategy.RATIO_16_9_FALLBACK_AUTO_STRATEGY).build();
                Preview p = new Preview.Builder().setResolutionSelector(formato).build();
                p.setSurfaceProvider(anteprima.getSurfaceProvider());
                ImageAnalysis a = new ImageAnalysis.Builder()
                        .setResolutionSelector(new ResolutionSelector.Builder()
                                .setAspectRatioStrategy(new AspectRatioStrategy(AspectRatio.RATIO_16_9, AspectRatioStrategy.FALLBACK_RULE_AUTO))
                                .setResolutionStrategy(new ResolutionStrategy(new android.util.Size(1920, 1080),
                                        ResolutionStrategy.FALLBACK_RULE_CLOSEST_LOWER_THEN_HIGHER)).build())
                        .setOutputImageFormat(ImageAnalysis.OUTPUT_IMAGE_FORMAT_RGBA_8888)
                        .setOutputImageRotationEnabled(true)
                        .setBackpressureStrategy(ImageAnalysis.STRATEGY_KEEP_ONLY_LATEST).build();
                a.setAnalyzer(analisi, this::analizza);
                camere.unbindAll();
                camere.bindToLifecycle(this, camere.hasCamera(CameraSelector.DEFAULT_BACK_CAMERA)
                        ? CameraSelector.DEFAULT_BACK_CAMERA : CameraSelector.DEFAULT_FRONT_CAMERA, p, a);
            } catch (Exception e) {
                messaggio("Telecamera non disponibile. Funziona \"Prova con una foto\".");
            }
        }, getMainExecutor());
    }

    /** Thread di analisi: un'immagine della telecamera. */
    private void analizza(ImageProxy img) {
        try (img) {
            if (riconoscitore == null || !telecameraAttiva) return;
            long adesso = SystemClock.elapsedRealtime();
            if (inizio == 0) inizio = adesso;
            Bitmap b = img.toBitmap();
            List<Lettura> letture = leggi(b);
            letture.removeIf(l -> l.confidenza() < CONFIDENZA);
            List<Voce> elenco = archivio.elenco();
            List<Riquadri.Riquadro> disegni = new ArrayList<>();
            for (Lettura l : letture) {
                Regole.Controllo c = Regole.controlla(l.targa(), elenco, LocalDate.now());
                disegni.add(new Riquadri.Riquadro(l, colorePieno(c.esito())));
                if (!conferma.aggiungi(l.targa(), adesso, !c.esito().equals("sconosciuta"))) continue;
                String apertura = apriDaSolo(c.esito(), adesso);
                archivio.registra(l, c, apertura);
                sulloSchermo(() -> {
                    if (foto.getVisibility() == View.VISIBLE) return;
                    risultato.removeAllViews();
                    risultato.addView(riga(l, c, apertura));
                });
            }
            int w = b.getWidth(), h = b.getHeight();
            sulloSchermo(() -> { if (foto.getVisibility() != View.VISIBLE) riquadri.mostra(disegni, w, h); });
        } catch (Exception e) {
            sulloSchermo(() -> messaggio("Errore durante la lettura: " + e));
        }
    }

    private List<Lettura> leggi(Bitmap b) throws Exception {
        int w = b.getWidth(), h = b.getHeight();
        int[] pixel = new int[w * h];
        b.getPixels(pixel, 0, w, 0, 0, w, h);
        return riconoscitore.leggi(pixel, w, h);
    }

    // --- foto -----------------------------------------------------------------

    /** Legge una foto. Non registra passaggi e non apre il cancello. */
    private void provaFoto(Uri uri) {
        if (uri == null) return;
        telecameraAttiva = false;
        messaggio("Lettura in corso…");
        analisi.execute(() -> {
            try {
                Bitmap b = ImageDecoder.decodeBitmap(ImageDecoder.createSource(getContentResolver(), uri), (d, info, s) -> {
                    d.setAllocator(ImageDecoder.ALLOCATOR_SOFTWARE);
                    int lato = Math.max(info.getSize().getWidth(), info.getSize().getHeight());
                    if (lato > 2560) d.setTargetSize(Math.max(1, info.getSize().getWidth() * 2560 / lato),
                            Math.max(1, info.getSize().getHeight() * 2560 / lato));
                });
                List<Lettura> letture = leggi(b);
                List<Voce> elenco = archivio.elenco();
                sulloSchermo(() -> {
                    foto.setImageBitmap(b);
                    foto.setVisibility(View.VISIBLE);
                    provaFoto.setText("Torna alla telecamera");
                    risultato.removeAllViews();
                    List<Riquadri.Riquadro> disegni = new ArrayList<>();
                    for (Lettura l : letture) {
                        Regole.Controllo c = Regole.controlla(l.targa(), elenco, LocalDate.now());
                        disegni.add(new Riquadri.Riquadro(l, colorePieno(c.esito())));
                        if (risultato.getChildCount() < 3) risultato.addView(riga(l, c, ""));
                    }
                    if (letture.isEmpty()) messaggio("Nessuna targa trovata. Prova con una foto più ravvicinata.");
                    riquadri.mostra(disegni, b.getWidth(), b.getHeight());
                });
            } catch (Exception e) {
                sulloSchermo(() -> { chiudiFoto(); messaggio("Foto non leggibile."); });
            }
        });
    }

    private void chiudiFoto() {
        foto.setVisibility(View.GONE);
        foto.setImageDrawable(null);
        riquadri.mostra(List.of(), 1, 1);
        provaFoto.setText("Prova con una foto");
        pronta();
        inizio = 0;
        telecameraAttiva = scheda == 0;
    }

    // --- cancello -------------------------------------------------------------

    private String impulso() {
        return RELE.apri(pref.getString("url", ""), pref.getString("utente", ""), pref.getString("password", ""));
    }

    private String apriDaSolo(String esito, long adesso) {
        if (!esito.equals("autorizzata") || pref.getString("url", "").isEmpty() || !pref.getBoolean("automatico", false)) return "";
        if (inizio == 0 || adesso - inizio < ATTESA_APERTURA) return "non inviato: telecamera appena avviata";
        return impulso();
    }

    private void apriAMano() {
        new AlertDialog.Builder(this).setMessage("Aprire il cancello adesso?").setNegativeButton("Annulla", null)
                .setPositiveButton("Apri", (d, w) -> rete.execute(() -> {
                    String esito = impulso();
                    sulloSchermo(() -> avvisa("Cancello, " + esito));
                })).show();
    }

    private View vistaCancello() {
        LinearLayout v = pagina();
        v.addView(titolo("Relè del cancello"));
        v.addView(testo("Facoltativo. Il telefono deve essere sulla stessa rete Wi-Fi del relè."));
        EditText url = campo("Indirizzo del relè", pref.getString("url", ""), InputType.TYPE_TEXT_VARIATION_URI);
        v.addView(url);
        v.addView(testo("Shelly Plus / Gen2:\nhttp://192.168.1.60/rpc/Switch.Set?id=0&on=true&toggle_after=1\n"
                + "Shelly 1:\nhttp://192.168.1.60/relay/0?turn=on&timer=1"));
        EditText utente = campo("Utente (se richiesto)", pref.getString("utente", ""), 0);
        EditText password = campo("Password (se richiesta)", pref.getString("password", ""), InputType.TYPE_TEXT_VARIATION_PASSWORD);
        v.addView(utente);
        v.addView(password);
        CheckBox auto = new CheckBox(this);
        auto.setText("Apri da solo alle targhe autorizzate");
        auto.setChecked(pref.getBoolean("automatico", false));
        auto.setMinHeight(dp(48));
        v.addView(auto);
        v.addView(testo("Funziona solo con l'app aperta sulla scheda Telecamera. Una targa si può copiare su un foglio:"
                + " non usarla come unica sicurezza."));
        v.addView(pulsante("Salva", () -> {
            String u = url.getText().toString().trim();
            if (!u.isEmpty() && !u.matches("https?://[^/\\s]+\\S*")) {
                avvisa("L'indirizzo deve iniziare con http://");
                return;
            }
            pref.edit().putString("url", u).putString("utente", utente.getText().toString().trim())
                    .putString("password", password.getText().toString()).putBoolean("automatico", auto.isChecked()).apply();
            avvisa("Salvato");
        }));
        return scorri(v);
    }

    // --- archivio e passaggi --------------------------------------------------

    private View vistaArchivio() {
        LinearLayout v = pagina();
        List<Voce> elenco = archivio.elenco();
        v.addView(titolo("Targhe in archivio"));
        v.addView(pulsante("Aggiungi una targa", () -> modifica(new Voce("", "", "", "autorizzata", ""))));
        LinearLayout csv = new LinearLayout(this);
        csv.addView(pulsante("Importa CSV", () -> scegliCsv.launch("*/*")), new LinearLayout.LayoutParams(0, -2, 1));
        csv.addView(pulsante("Esporta CSV", () -> creaCsv.launch("targhe.csv")), new LinearLayout.LayoutParams(0, -2, 1));
        v.addView(csv);
        if (elenco.isEmpty()) v.addView(testo("Archivio vuoto."));
        for (Voce t : elenco) {
            String dettagli = (t.scadenza().isEmpty() ? "" : "fino al " + data(t.scadenza()) + "\n") + t.note();
            LinearLayout r = riga(t.targa(), t.stato(), t.nome(), dettagli.trim());
            r.addView(pulsante("Modifica", () -> modifica(t)));
            v.addView(r);
        }
        return scorri(v);
    }

    private View vistaPassaggi() {
        LinearLayout v = pagina();
        v.addView(titolo("Passaggi"));
        v.addView(testo("Si cancellano da soli dopo " + Archivio.GIORNI + " giorni."));
        List<Archivio.Passaggio> elenco = archivio.passaggi();
        if (elenco.isEmpty()) v.addView(testo("Nessun passaggio."));
        for (Archivio.Passaggio p : elenco) {
            LinearLayout r = riga(p.targa(), p.esito(), p.nome(), data(p.momento().substring(0, 10)) + " "
                    + p.momento().substring(11) + "\n" + dettagli(p.confidenza(), p.simileA(), p.apertura()));
            v.addView(r);
        }
        return scorri(v);
    }

    private void modifica(Voce t) {
        LinearLayout v = pagina();
        boolean nuova = archivio.elenco().stream().noneMatch(x -> x.targa().equals(t.targa()));
        EditText targa = campo("Targa", t.targa(), InputType.TYPE_TEXT_FLAG_CAP_CHARACTERS | InputType.TYPE_TEXT_FLAG_NO_SUGGESTIONS);
        targa.setEnabled(nuova);
        EditText nome = campo("Nome", t.nome(), InputType.TYPE_TEXT_FLAG_CAP_WORDS);
        EditText note = campo("Note", t.note(), InputType.TYPE_TEXT_FLAG_CAP_SENTENCES);
        CheckBox bloccata = new CheckBox(this);
        bloccata.setText("Bloccata");
        bloccata.setMinHeight(dp(48));
        bloccata.setChecked(t.stato().equals("bloccata"));
        String[] scadenza = {t.scadenza()};
        Button scade = pulsante("", null);
        Runnable etichetta = () -> scade.setText(scadenza[0].isEmpty() ? "Senza scadenza" : "Valida fino al " + data(scadenza[0]));
        etichetta.run();
        scade.setOnClickListener(x -> {
            LocalDate d = scadenza[0].isEmpty() ? LocalDate.now() : LocalDate.parse(scadenza[0]);
            DatePickerDialog dd = new DatePickerDialog(this, (w, a, m, g) -> {
                scadenza[0] = LocalDate.of(a, m + 1, g).toString();
                etichetta.run();
            }, d.getYear(), d.getMonthValue() - 1, d.getDayOfMonth());
            dd.setButton(DatePickerDialog.BUTTON_NEUTRAL, "Senza scadenza", (w, b) -> {
                scadenza[0] = "";
                etichetta.run();
            });
            dd.show();
        });
        for (View x : new View[] {targa, nome, note, bloccata, scade}) v.addView(x);
        AlertDialog.Builder b = new AlertDialog.Builder(this).setTitle(nuova ? "Nuova targa" : "Modifica targa")
                .setView(scorri(v)).setNegativeButton("Annulla", null).setPositiveButton("Salva", null);
        if (!nuova) b.setNeutralButton("Elimina", (d, w) -> new AlertDialog.Builder(this)
                .setMessage("Eliminare " + t.targa() + " dall'archivio?").setNegativeButton("Annulla", null)
                .setPositiveButton("Elimina", (d2, w2) -> { archivio.elimina(t.targa()); mostra(1); }).show());
        AlertDialog d = b.show();
        // Impostato dopo: con un dato sbagliato la finestra resta aperta.
        d.getButton(AlertDialog.BUTTON_POSITIVE).setOnClickListener(x -> {
            try {
                archivio.salva(List.of(Regole.valida(targa.getText().toString(), nome.getText().toString(),
                        note.getText().toString(), bloccata.isChecked() ? "bloccata" : "autorizzata", scadenza[0])));
                d.dismiss();
                if (foto.getVisibility() == View.VISIBLE) chiudiFoto();
                mostra(1);
            } catch (IllegalArgumentException e) {
                targa.setError(e.getMessage());
            }
        });
    }

    private void importa(Uri uri) {
        if (uri == null) return;
        try (InputStream in = getContentResolver().openInputStream(uri)) {
            List<Voce> voci = Csv.leggi(new String(tutto(in), StandardCharsets.UTF_8));
            archivio.salva(voci);
            mostra(1);
            avvisa("Targhe importate: " + voci.size());
        } catch (IllegalArgumentException e) {
            avvisa(e.getMessage());
        } catch (Exception e) {
            avvisa("File non leggibile");
        }
    }

    private void esporta(Uri uri) {
        if (uri == null) return;
        try (OutputStream out = getContentResolver().openOutputStream(uri, "wt")) {
            out.write(Csv.scrivi(archivio.elenco()).getBytes(StandardCharsets.UTF_8));
            avvisa("Archivio esportato");
        } catch (Exception e) {
            avvisa("Esportazione non riuscita");
        }
    }

    // --- interfaccia ----------------------------------------------------------

    private void mostra(int n) {
        scheda = n;
        for (int i = 0; i < pulsanti.length; i++) {
            pulsanti[i].setTypeface(null, i == n ? Typeface.BOLD : Typeface.NORMAL);
            pulsanti[i].setTextColor(getColor(i == n ? R.color.accento : R.color.sconosciuta));
            pulsanti[i].setSelected(i == n);
        }
        contenuto.removeAllViews();
        contenuto.addView(switch (n) {
            case 1 -> vistaArchivio();
            case 2 -> vistaPassaggi();
            case 3 -> vistaCancello();
            default -> vistaTelecamera;
        });
        apri.setVisibility(pref.getString("url", "").isEmpty() ? View.GONE : View.VISIBLE);
        boolean attiva = n == 0 && foto.getVisibility() != View.VISIBLE;
        if (attiva && !telecameraAttiva) inizio = 0;
        telecameraAttiva = attiva;
        if (n == 0) getWindow().addFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
        else getWindow().clearFlags(WindowManager.LayoutParams.FLAG_KEEP_SCREEN_ON);
    }

    private LinearLayout riga(Lettura l, Regole.Controllo c, String apertura) {
        LinearLayout r = riga(l.targa(), c.esito(), c.nome(), dettagli(l.confidenza(), c.simileA(), apertura));
        if (c.esito().equals("sconosciuta"))
            r.addView(pulsante("Aggiungi", () -> modifica(new Voce(l.targa(), "", "", "autorizzata", ""))));
        return r;
    }

    private LinearLayout riga(String targa, String esito, String nome, String dettagli) {
        LinearLayout r = new LinearLayout(this);
        r.setGravity(Gravity.CENTER_VERTICAL);
        r.setPadding(0, dp(8), 0, dp(8));
        LinearLayout t = colonna();
        TextView a = new TextView(this);
        a.setText(targa);
        a.setTextSize(22);
        a.setTypeface(Typeface.MONOSPACE, Typeface.BOLD);
        TextView b = new TextView(this);
        b.setText(nome.isEmpty() ? esito : esito + " · " + nome);
        b.setTextSize(16);
        b.setTypeface(null, Typeface.BOLD);
        b.setTextColor(colore(esito));
        t.addView(a);
        t.addView(b);
        if (!dettagli.isEmpty()) t.addView(testo(dettagli));
        r.addView(t, new LinearLayout.LayoutParams(0, -2, 1));
        return r;
    }

    private static String dettagli(float confidenza, String simileA, String apertura) {
        return "confidenza " + Math.round(confidenza * 100) + "%"
                + (simileA.isEmpty() ? "" : "\nquasi uguale a " + simileA + ": controllare")
                + (apertura.isEmpty() ? "" : "\ncancello: " + apertura);
    }

    private void messaggio(String s) {
        risultato.removeAllViews();
        risultato.addView(testo(s));
    }

    private void pronta() {
        if (riconoscitore == null) return;
        messaggio(checkSelfPermission(Manifest.permission.CAMERA) == PackageManager.PERMISSION_GRANTED
                ? "Inquadra una targa."
                : "Senza permesso per la telecamera funziona solo \"Prova con una foto\".");
    }

    private void avvisa(String s) { Toast.makeText(this, s, Toast.LENGTH_LONG).show(); }

    private void sulloSchermo(Runnable r) { runOnUiThread(() -> { if (!isDestroyed()) r.run(); }); }

    private static String data(String iso) { return iso.substring(8) + "/" + iso.substring(5, 7) + "/" + iso.substring(0, 4); }

    private int colore(String esito) {
        return getColor(switch (esito) {
            case "autorizzata" -> R.color.autorizzata;
            case "bloccata" -> R.color.bloccata;
            case "scaduta" -> R.color.scaduta;
            default -> R.color.sconosciuta;
        });
    }

    /** Colori scuri per i riquadri, leggibili con scritta bianca anche nel tema notturno. */
    private static int colorePieno(String esito) {
        return switch (esito) {
            case "autorizzata" -> 0xFF1C7A35;
            case "bloccata" -> 0xFFB3261E;
            case "scaduta" -> 0xFF935600;
            default -> 0xFF5D6770;
        };
    }

    private int dp(int n) { return Math.round(n * getResources().getDisplayMetrics().density); }

    private LinearLayout colonna() {
        LinearLayout v = new LinearLayout(this);
        v.setOrientation(LinearLayout.VERTICAL);
        return v;
    }

    private LinearLayout pagina() {
        LinearLayout v = colonna();
        v.setPadding(dp(16), dp(12), dp(16), dp(24));
        return v;
    }

    private View scorri(View v) {
        ScrollView s = new ScrollView(this);
        s.addView(v, new ViewGroup.LayoutParams(-1, -2));
        return s;
    }

    private TextView titolo(String s) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(20);
        t.setTypeface(null, Typeface.BOLD);
        t.setPadding(0, 0, 0, dp(8));
        return t;
    }

    private TextView testo(String s) {
        TextView t = new TextView(this);
        t.setText(s);
        t.setTextSize(14);
        t.setPadding(0, dp(2), 0, dp(2));
        return t;
    }

    private Button pulsante(String s, Runnable azione) {
        Button b = new Button(this);
        b.setText(s);
        b.setAllCaps(false);
        if (azione != null) b.setOnClickListener(v -> azione.run());
        return b;
    }

    private EditText campo(String nome, String valore, int tipo) {
        EditText e = new EditText(this);
        e.setHint(nome);
        e.setInputType(InputType.TYPE_CLASS_TEXT | tipo);
        e.setText(valore);
        e.setMinHeight(dp(48));
        return e;
    }

    private byte[] asset(String nome) throws Exception {
        try (InputStream in = getAssets().open(nome)) { return tutto(in); }
    }

    /** InputStream.readAllBytes esiste solo da Android 13. */
    private static byte[] tutto(InputStream in) throws Exception {
        var out = new java.io.ByteArrayOutputStream();
        byte[] b = new byte[65536];
        for (int n; (n = in.read(b)) > 0; ) out.write(b, 0, n);
        return out.toByteArray();
    }
}
