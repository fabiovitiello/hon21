package it.targhe;

import android.content.Context;
import android.graphics.Canvas;
import android.graphics.Paint;
import android.view.View;
import java.util.List;

/** Disegna i riquadri sopra l'immagine, centrata e intera nella vista. */
final class Riquadri extends View {
    record Riquadro(Lettura lettura, int colore) {}

    private final Paint p = new Paint(Paint.ANTI_ALIAS_FLAG);
    private List<Riquadro> riquadri = List.of();
    private int l = 1, a = 1;

    Riquadri(Context c) { super(c); }

    void mostra(List<Riquadro> r, int larghezza, int altezza) {
        riquadri = r;
        l = larghezza;
        a = altezza;
        invalidate();
    }

    @Override protected void onDraw(Canvas c) {
        float s = Math.min((float) getWidth() / l, (float) getHeight() / a), d = getResources().getDisplayMetrics().density;
        float ox = (getWidth() - l * s) / 2, oy = (getHeight() - a * s) / 2;
        for (Riquadro r : riquadri) {
            Lettura t = r.lettura();
            float x1 = ox + t.x1() * s, y1 = oy + t.y1() * s, x2 = ox + t.x2() * s, y2 = oy + t.y2() * s;
            p.setColor(r.colore());
            p.setStyle(Paint.Style.STROKE);
            p.setStrokeWidth(3 * d);
            c.drawRect(x1, y1, x2, y2, p);
            p.setStyle(Paint.Style.FILL);
            p.setTextSize(18 * d);
            float w = p.measureText(t.targa()) + 12 * d, h = 26 * d;
            float x = Math.max(0, Math.min(x1, getWidth() - w)), y = y1 >= h ? y1 - h : y2;
            c.drawRect(x, y, x + w, y + h, p);
            p.setColor(0xFFFFFFFF);
            c.drawText(t.targa(), x + 6 * d, y + 19 * d, p);
        }
    }
}
