package it.targhe;

import android.content.ContentValues;
import android.content.Context;
import android.database.Cursor;
import android.database.sqlite.SQLiteDatabase;
import android.database.sqlite.SQLiteOpenHelper;
import java.time.LocalDateTime;
import java.time.temporal.ChronoUnit;
import java.util.ArrayList;
import java.util.List;

/** Targhe e passaggi, solo nella memoria privata dell'app. */
final class Archivio extends SQLiteOpenHelper {
    static final int GIORNI = 3;

    record Passaggio(String momento, String targa, String esito, String nome, String simileA,
                     float confidenza, String apertura) {}

    Archivio(Context c) { super(c, "targhe.db", null, 1); }

    @Override public void onCreate(SQLiteDatabase db) {
        db.execSQL("CREATE TABLE targhe (targa TEXT PRIMARY KEY, nome TEXT, note TEXT, stato TEXT, scadenza TEXT)");
        db.execSQL("CREATE TABLE passaggi (id INTEGER PRIMARY KEY, momento TEXT, targa TEXT, esito TEXT, nome TEXT,"
                + " simile_a TEXT, confidenza REAL, apertura TEXT)");
    }

    @Override public void onUpgrade(SQLiteDatabase db, int da, int a) {}

    void salva(List<Voce> voci) {
        SQLiteDatabase db = getWritableDatabase();
        db.beginTransaction();
        try {
            for (Voce v : voci)
                db.execSQL("INSERT OR REPLACE INTO targhe VALUES (?, ?, ?, ?, ?)",
                        new Object[] {v.targa(), v.nome(), v.note(), v.stato(), v.scadenza()});
            db.setTransactionSuccessful();
        } finally {
            db.endTransaction();
        }
    }

    void elimina(String targa) { getWritableDatabase().delete("targhe", "targa = ?", new String[] {targa}); }

    List<Voce> elenco() {
        List<Voce> r = new ArrayList<>();
        try (Cursor c = getReadableDatabase().rawQuery("SELECT targa, nome, note, stato, scadenza FROM targhe ORDER BY targa", null)) {
            while (c.moveToNext())
                r.add(new Voce(c.getString(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4)));
        }
        return r;
    }

    void registra(Lettura l, Regole.Controllo k, String apertura) {
        ContentValues v = new ContentValues();
        v.put("momento", LocalDateTime.now().truncatedTo(ChronoUnit.SECONDS).toString());
        v.put("targa", l.targa());
        v.put("esito", k.esito());
        v.put("nome", k.nome());
        v.put("simile_a", k.simileA());
        v.put("confidenza", l.confidenza());
        v.put("apertura", apertura);
        getWritableDatabase().insertOrThrow("passaggi", null, v);
    }

    /** Ultimi passaggi; prima cancella quelli troppo vecchi. */
    List<Passaggio> passaggi() {
        getWritableDatabase().delete("passaggi", "momento < ?",
                new String[] {LocalDateTime.now().minusDays(GIORNI).toString()});
        List<Passaggio> r = new ArrayList<>();
        try (Cursor c = getReadableDatabase().rawQuery("SELECT momento, targa, esito, nome, simile_a, confidenza, apertura"
                + " FROM passaggi ORDER BY id DESC LIMIT 100", null)) {
            while (c.moveToNext())
                r.add(new Passaggio(c.getString(0), c.getString(1), c.getString(2), c.getString(3), c.getString(4),
                        c.getFloat(5), c.getString(6)));
        }
        return r;
    }
}
