# Runs AFTER build_widget.py.
# Replaces the simple widgets with 5 custom-drawn (Canvas) professional widgets:
#   Flip Dark, Flip Gold, Emerald (progress ring), Slate (schedule list), Minimal.
# Also adds: launcher screen with live previews, lock-screen countdown notification,
# and a 1-minute refresh so the next-prayer name never gets stuck.
import os

PKG = 'app/src/main/java/com/gujrat/prayerwidget/'
RES = 'app/src/main/res/'
for d in (PKG, RES + 'layout', RES + 'xml'):
    os.makedirs(d, exist_ok=True)

def w(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

# ------------------------------------------------ one tiny layout for all widgets
w(RES + 'layout/widget_canvas.xml', '''<?xml version="1.0" encoding="utf-8"?>
<FrameLayout xmlns:android="http://schemas.android.com/apk/res/android"
    android:id="@+id/widget_root"
    android:layout_width="match_parent"
    android:layout_height="match_parent">
    <ImageView
        android:id="@+id/widget_img"
        android:layout_width="match_parent"
        android:layout_height="match_parent"
        android:scaleType="fitXY" />
</FrameLayout>
''')

def info(name, minw, minh, cw, ch):
    w(RES + f'xml/widget_info_{name}.xml',
      '<?xml version="1.0" encoding="utf-8"?>\n'
      '<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"\n'
      f'    android:minWidth="{minw}dp" android:minHeight="{minh}dp"\n'
      f'    android:targetCellWidth="{cw}" android:targetCellHeight="{ch}"\n'
      '    android:updatePeriodMillis="1800000"\n'
      '    android:initialLayout="@layout/widget_canvas"\n'
      '    android:resizeMode="horizontal|vertical"\n'
      '    android:widgetCategory="home_screen">\n'
      '</appwidget-provider>\n')

info('flipdark', 250, 180, 4, 3)
info('flipgold', 250, 180, 4, 3)
info('emerald', 250, 140, 4, 2)
info('slate', 250, 140, 4, 2)
info('minimal', 110, 70, 2, 1)

# ----------------------------------------------------------------- manifest
def receiver(cls, label, inf):
    return (f'        <receiver android:name=".{cls}" android:exported="true" android:label="{label}">\n'
            '            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n'
            f'            <meta-data android:name="android.appwidget.provider" android:resource="@xml/{inf}" />\n'
            '        </receiver>\n')

w('app/src/main/AndroidManifest.xml',
  '<?xml version="1.0" encoding="utf-8"?>\n'
  '<manifest xmlns:android="http://schemas.android.com/apk/res/android">\n'
  '    <uses-permission android:name="android.permission.RECEIVE_BOOT_COMPLETED" />\n'
  '    <uses-permission android:name="android.permission.POST_NOTIFICATIONS" />\n'
  '    <application android:allowBackup="true" android:label="Prayer Widget"\n'
  '        android:icon="@android:drawable/ic_menu_recent_history"\n'
  '        android:theme="@android:style/Theme.DeviceDefault">\n'
  '        <activity android:name=".MainActivity" android:exported="true">\n'
  '            <intent-filter>\n'
  '                <action android:name="android.intent.action.MAIN" />\n'
  '                <category android:name="android.intent.category.LAUNCHER" />\n'
  '            </intent-filter>\n'
  '        </activity>\n'
  + receiver('FlipDarkWidget', 'Prayer - Flip Dark', 'widget_info_flipdark')
  + receiver('FlipGoldWidget', 'Prayer - Flip Gold', 'widget_info_flipgold')
  + receiver('EmeraldWidget', 'Prayer - Emerald Ring', 'widget_info_emerald')
  + receiver('SlateWidget', 'Prayer - Slate List', 'widget_info_slate')
  + receiver('MinimalWidget', 'Prayer - Minimal', 'widget_info_minimal') +
  '        <receiver android:name=".TickReceiver" android:exported="false" />\n'
  '        <receiver android:name=".BootReceiver" android:exported="true">\n'
  '            <intent-filter>\n'
  '                <action android:name="android.intent.action.BOOT_COMPLETED" />\n'
  '                <action android:name="android.intent.action.MY_PACKAGE_REPLACED" />\n'
  '                <action android:name="android.intent.action.TIME_SET" />\n'
  '                <action android:name="android.intent.action.TIMEZONE_CHANGED" />\n'
  '            </intent-filter>\n'
  '        </receiver>\n'
  '    </application>\n'
  '</manifest>\n')

# old files from build_widget.py that are replaced
for old in ('PrayerWidgetClassic.kt', 'PrayerWidgetGold.kt', 'PrayerWidgetSlate.kt', 'BootReceiver.kt'):
    p = PKG + old
    if os.path.exists(p):
        os.remove(p)

# ================================================================= Kotlin
w(PKG + 'WidgetRenderer.kt', r'''package com.gujrat.prayerwidget

import android.content.Context
import android.graphics.Bitmap
import android.graphics.Canvas
import android.graphics.LinearGradient
import android.graphics.Paint
import android.graphics.Path
import android.graphics.Rect
import android.graphics.RectF
import android.graphics.Shader
import android.graphics.Typeface
import androidx.core.content.res.ResourcesCompat
import java.util.Calendar
import kotlin.math.ceil
import kotlin.math.min

/** Draws every widget style onto a Bitmap, so design is identical on every phone. */
object WidgetRenderer {
    const val FLIP_DARK = 0
    const val FLIP_GOLD = 1
    const val EMERALD = 2
    const val SLATE = 3
    const val MINIMAL = 4

    val NAMES = listOf("Flip Dark", "Flip Gold", "Emerald Ring", "Slate List", "Minimal")

    fun defaultSize(style: Int): Pair<Int, Int> = when (style) {
        MINIMAL -> Pair(150, 90)
        EMERALD, SLATE -> Pair(300, 160)
        else -> Pair(300, 200)
    }

    private class Pal(
        val bg1: Int, val bg2: Int, val cardTop: Int, val cardBot: Int,
        val digit: Int, val accent: Int, val text: Int, val sub: Int
    )

    private val DARK = Pal(
        0xFF181A20.toInt(), 0xFF0A0B0E.toInt(), 0xFF383B43.toInt(), 0xFF272A30.toInt(),
        0xFFFFFFFF.toInt(), 0xFF34D399.toInt(), 0xFFFFFFFF.toInt(), 0xFF8B93A1.toInt()
    )
    private val GOLD = Pal(
        0xFF211A0F.toInt(), 0xFF0D0A05.toInt(), 0xFF4D3E1C.toInt(), 0xFF352B12.toInt(),
        0xFFF5C451.toInt(), 0xFFF5C451.toInt(), 0xFFFFF3D0.toInt(), 0xFFB59A5B.toInt()
    )

    private var urduFace: Typeface? = null

    private fun urdu(ctx: Context): Typeface {
        val cached = urduFace
        if (cached != null) return cached
        var f: Typeface? = null
        try {
            f = ResourcesCompat.getFont(ctx, R.font.jameel_noori_nastaleeq)
        } catch (e: Exception) {
        }
        val face = f ?: Typeface.DEFAULT
        urduFace = face
        return face
    }

    // ---------------------------------------------------------- small helpers
    private fun al(color: Int, a: Int): Int = (color and 0x00FFFFFF) or (a shl 24)

    private fun paint(color: Int, size: Float, face: Typeface?, bold: Boolean): Paint {
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.color = color
        p.textSize = size
        if (face != null) {
            p.typeface = face
        } else if (bold) {
            p.typeface = Typeface.create("sans-serif-medium", Typeface.BOLD)
        } else {
            p.typeface = Typeface.create("sans-serif", Typeface.NORMAL)
        }
        return p
    }

    private fun fit(p: Paint, text: String, maxW: Float) {
        var guard = 0
        while (p.measureText(text) > maxW && p.textSize > 4f && guard < 40) {
            p.textSize = p.textSize * 0.92f
            guard++
        }
    }

    private fun offsetY(p: Paint, ref: String): Float {
        val b = Rect()
        p.getTextBounds(ref, 0, ref.length, b)
        return -(b.top + b.bottom) / 2f
    }

    /** align: 0 = left, 1 = center, 2 = right. cy is the vertical CENTER of the text. */
    private fun drawAt(c: Canvas, text: String, x: Float, cy: Float, p: Paint, align: Int, ref: String) {
        p.textAlign = when (align) {
            0 -> Paint.Align.LEFT
            2 -> Paint.Align.RIGHT
            else -> Paint.Align.CENTER
        }
        c.drawText(text, x, cy + offsetY(p, ref), p)
    }

    private fun bg(c: Canvas, w: Int, h: Int, d: Float, c1: Int, c2: Int) {
        val r = 22f * d
        val p = Paint(Paint.ANTI_ALIAS_FLAG)
        p.shader = LinearGradient(0f, 0f, 0f, h.toFloat(), c1, c2, Shader.TileMode.CLAMP)
        c.drawRoundRect(RectF(0f, 0f, w.toFloat(), h.toFloat()), r, r, p)
        val s = Paint(Paint.ANTI_ALIAS_FLAG)
        s.style = Paint.Style.STROKE
        s.strokeWidth = d
        s.color = 0x22FFFFFF
        c.drawRoundRect(RectF(d / 2f, d / 2f, w - d / 2f, h - d / 2f), r, r, s)
    }

    private fun chip(c: Canvas, text: String, right: Float, top: Float, d: Float, color: Int) {
        val tp = paint(color, 10f * d, null, true)
        val tw = tp.measureText(text)
        val cw = tw + 18f * d
        val ch = 20f * d
        val fill = Paint(Paint.ANTI_ALIAS_FLAG)
        fill.color = al(color, 0x26)
        c.drawRoundRect(RectF(right - cw, top, right, top + ch), ch / 2f, ch / 2f, fill)
        drawAt(c, text, right - cw / 2f, top + ch / 2f, tp, 1, "Gujrat")
    }

    private fun urduName(name: String): String = PrayerCalc.URDU[name] ?: ""

    private fun hm(n: NextPrayer): Pair<Int, Int> {
        val mins = ceil(n.totalSecs / 60.0).toInt()
        return Pair(min(mins / 60, 99), mins % 60)
    }

    private fun two(v: Int): String = if (v < 10) "0$v" else v.toString()

    /** 0..1 : how much of the gap between the previous and next prayer has passed */
    private fun frac(n: NextPrayer): Float {
        val cal = Calendar.getInstance()
        val now = cal.get(Calendar.HOUR_OF_DAY) * 60f + cal.get(Calendar.MINUTE) + cal.get(Calendar.SECOND) / 60f
        var nextM = 0f
        for (p in n.all) if (p.first == n.name) nextM = p.second.toFloat()
        if (nextM <= now) nextM += 1440f
        var prevM = 0f
        var found = false
        var mx = 0f
        for (p in n.all) {
            val m = p.second.toFloat()
            if (m > mx) mx = m
            if (m <= now && (!found || m > prevM)) {
                prevM = m
                found = true
            }
        }
        if (!found) prevM = mx - 1440f
        val total = nextM - prevM
        return if (total <= 0f) 0f else ((now - prevM) / total).coerceIn(0f, 1f)
    }

    // ------------------------------------------------------------------ entry
    fun render(ctx: Context, style: Int, w: Int, h: Int, d: Float): Bitmap {
        val bmp = Bitmap.createBitmap(w, h, Bitmap.Config.ARGB_8888)
        val c = Canvas(bmp)
        val n = Refresher.next()
        when (style) {
            FLIP_DARK -> flip(ctx, c, w, h, d, n, DARK)
            FLIP_GOLD -> flip(ctx, c, w, h, d, n, GOLD)
            EMERALD -> emerald(ctx, c, w, h, d, n)
            SLATE -> slate(ctx, c, w, h, d, n)
            else -> minimal(ctx, c, w, h, d, n)
        }
        return bmp
    }

    // -------------------------------------------------------------- flip clock
    private fun flipCard(c: Canvas, x: Float, y: Float, cw: Float, ch: Float, d: Float, digit: Int, pal: Pal) {
        val r = 10f * d
        val rect = RectF(x, y, x + cw, y + ch)
        val path = Path()
        path.addRoundRect(rect, r, r, Path.Direction.CW)
        c.save()
        c.clipPath(path)
        val top = Paint(Paint.ANTI_ALIAS_FLAG)
        top.color = pal.cardTop
        c.drawRect(x, y, x + cw, y + ch / 2f, top)
        val bot = Paint(Paint.ANTI_ALIAS_FLAG)
        bot.color = pal.cardBot
        c.drawRect(x, y + ch / 2f, x + cw, y + ch, bot)
        c.restore()

        val dp = paint(pal.digit, ch * 0.9f, Typeface.create("sans-serif-condensed", Typeface.BOLD), true)
        drawAt(c, digit.toString(), x + cw / 2f, y + ch / 2f, dp, 1, "8")

        // hinge line + side tabs, like a real flip clock
        val hinge = Paint()
        hinge.color = 0xCC000000.toInt()
        c.drawRect(x, y + ch / 2f - 1.2f * d, x + cw, y + ch / 2f + 1.2f * d, hinge)
        val tab = Paint(Paint.ANTI_ALIAS_FLAG)
        tab.color = al(pal.sub, 0xB0)
        c.drawRoundRect(RectF(x - 2f * d, y + ch / 2f - 7f * d, x + 3f * d, y + ch / 2f + 7f * d), 2f * d, 2f * d, tab)
        c.drawRoundRect(RectF(x + cw - 3f * d, y + ch / 2f - 7f * d, x + cw + 2f * d, y + ch / 2f + 7f * d), 2f * d, 2f * d, tab)
    }

    private fun flip(ctx: Context, c: Canvas, w: Int, h: Int, d: Float, n: NextPrayer, pal: Pal) {
        bg(c, w, h, d, pal.bg1, pal.bg2)
        val wf = w.toFloat()
        val hf = h.toFloat()
        val pad = 14f * d
        val showSched = hf >= 165f * d
        val showCredit = hf >= 205f * d
        val face = urdu(ctx)

        // header
        val label = paint(pal.sub, 9f * d, null, true)
        label.letterSpacing = 0.12f
        c.drawText("NEXT PRAYER", pad, pad + 9f * d, label)
        val nameP = paint(pal.text, 19f * d, null, true)
        val nameBase = pad + 9f * d + 23f * d
        c.drawText(n.name, pad, nameBase, nameP)
        val ur = paint(pal.accent, 22f * d, face, false)
        c.drawText(urduName(n.name), pad + nameP.measureText(n.name) + 9f * d, nameBase, ur)
        chip(c, "Gujrat", wf - pad, pad - 2f * d, d, pal.accent)
        val headerBottom = nameBase + 8f * d

        // regions
        val schedH = if (showSched) 42f * d else 0f
        val creditH = if (showCredit) 12f * d else 0f
        val labelH = 15f * d
        val digitsTop = headerBottom
        val digitsBottom = hf - pad - schedH - creditH - labelH
        val areaH = digitsBottom - digitsTop
        val availW = wf - 2f * pad
        val gapIn = 6f * d
        val gapGrp = 16f * d
        val cardW = (availW - gapGrp - 2f * gapIn) / 4f
        val cardH = min(areaH, cardW * 1.3f)
        val cardY = digitsTop + (areaH - cardH) / 2f

        val t = hm(n)
        val digits = intArrayOf(t.first / 10, t.first % 10, t.second / 10, t.second % 10)
        for (i in 0..3) {
            val x = pad + i * cardW + (i % 2) * gapIn + (i / 2) * (gapIn + gapGrp)
            flipCard(c, x, cardY, cardW, cardH, d, digits[i], pal)
        }
        val lp = paint(pal.sub, 9f * d, null, true)
        lp.letterSpacing = 0.15f
        val g1 = pad + (2f * cardW + gapIn) / 2f
        val g2 = pad + 2f * cardW + gapIn + gapGrp + (2f * cardW + gapIn) / 2f
        drawAt(c, "HOURS", g1, digitsBottom + 9f * d, lp, 1, "H")
        drawAt(c, "MINUTES", g2, digitsBottom + 9f * d, lp, 1, "H")

        // schedule row
        if (showSched) {
            val top = hf - pad - creditH - schedH
            val colW = availW / 5f
            for (i in 0..4) {
                val p = n.all[i]
                val isNext = p.first == n.name
                val x = pad + i * colW
                if (isNext) {
                    val pill = Paint(Paint.ANTI_ALIAS_FLAG)
                    pill.color = al(pal.accent, 0x2A)
                    c.drawRoundRect(RectF(x + 2f * d, top, x + colW - 2f * d, top + schedH), 10f * d, 10f * d, pill)
                }
                val un = paint(if (isNext) pal.accent else 0xCCFFFFFF.toInt(), 14f * d, face, false)
                fit(un, urduName(p.first), colW - 6f * d)
                drawAt(c, urduName(p.first), x + colW / 2f, top + 14f * d, un, 1, "\u0639")
                val tp = paint(if (isNext) pal.accent else 0xAAFFFFFF.toInt(), 10.5f * d, null, true)
                fit(tp, p.third, colW - 6f * d)
                drawAt(c, p.third, x + colW / 2f, top + 32f * d, tp, 1, "0")
            }
        }
        if (showCredit) {
            val cp = paint(0x66FFFFFF, 7f * d, null, false)
            drawAt(c, "Prepared by Arslan Aslam Gujrat Police", wf / 2f, hf - 9f * d, cp, 1, "P")
        }
    }

    // ----------------------------------------------------------- emerald ring
    private fun emerald(ctx: Context, c: Canvas, w: Int, h: Int, d: Float, n: NextPrayer) {
        bg(c, w, h, d, 0xFF0C6048.toInt(), 0xFF032A20.toInt())
        val wf = w.toFloat()
        val hf = h.toFloat()
        val pad = 14f * d
        val face = urdu(ctx)
        val showSched = hf >= 175f * d
        val schedH = if (showSched) 40f * d else 0f
        val areaTop = pad
        val areaBottom = hf - pad - schedH - (if (showSched) 4f * d else 0f)
        val areaH = areaBottom - areaTop
        val ringD = min(areaH, wf * 0.40f)
        val cx = pad + ringD / 2f
        val cy = areaTop + areaH / 2f
        val sw = ringD * 0.09f

        val rect = RectF(cx - ringD / 2f + sw / 2f, cy - ringD / 2f + sw / 2f, cx + ringD / 2f - sw / 2f, cy + ringD / 2f - sw / 2f)
        val track = Paint(Paint.ANTI_ALIAS_FLAG)
        track.style = Paint.Style.STROKE
        track.strokeWidth = sw
        track.color = 0x33FFFFFF
        c.drawArc(rect, -90f, 360f, false, track)
        val prog = Paint(Paint.ANTI_ALIAS_FLAG)
        prog.style = Paint.Style.STROKE
        prog.strokeWidth = sw
        prog.strokeCap = Paint.Cap.ROUND
        prog.color = 0xFF6EE7B7.toInt()
        c.drawArc(rect, -90f, 360f * frac(n), false, prog)

        val t = hm(n)
        val tp = paint(0xFFFFFFFF.toInt(), ringD * 0.26f, Typeface.create("sans-serif-condensed", Typeface.BOLD), true)
        val ts = two(t.first) + ":" + two(t.second)
        fit(tp, ts, ringD * 0.62f)
        drawAt(c, ts, cx, cy - ringD * 0.05f, tp, 1, "8")
        val sp = paint(0xFFA7F3D0.toInt(), ringD * 0.09f, null, false)
        drawAt(c, "hr : min left", cx, cy + ringD * 0.20f, sp, 1, "h")

        // text block
        val tx = pad + ringD + 18f * d
        val maxW = wf - pad - tx
        val s = min(1f, areaH / (110f * d))
        val y0 = cy - 46f * d * s
        val lab = paint(0xFFA7F3D0.toInt(), 9f * d * s, null, true)
        lab.letterSpacing = 0.12f
        drawAt(c, "NEXT PRAYER", tx, y0, lab, 0, "N")
        val np = paint(0xFFFFFFFF.toInt(), 26f * d * s, null, true)
        fit(np, n.name, maxW)
        drawAt(c, n.name, tx, y0 + 26f * d * s, np, 0, "A")
        val up = paint(0xFF6EE7B7.toInt(), 26f * d * s, face, false)
        fit(up, urduName(n.name), maxW)
        drawAt(c, urduName(n.name), tx, y0 + 58f * d * s, up, 0, "\u0639")
        val timeP = paint(0xFFFFFFFF.toInt(), 15f * d * s, null, true)
        fit(timeP, n.timeText, maxW)
        drawAt(c, n.timeText, tx, y0 + 86f * d * s, timeP, 0, "0")
        chip(c, "Gujrat", wf - pad, pad - 2f * d, d, 0xFF6EE7B7.toInt())

        if (showSched) {
            val top = hf - pad - schedH
            val colW = (wf - 2f * pad) / 5f
            for (i in 0..4) {
                val p = n.all[i]
                val isNext = p.first == n.name
                val x = pad + i * colW
                if (isNext) {
                    val pill = Paint(Paint.ANTI_ALIAS_FLAG)
                    pill.color = 0x33FFFFFF
                    c.drawRoundRect(RectF(x + 2f * d, top, x + colW - 2f * d, top + schedH), 10f * d, 10f * d, pill)
                }
                val un = paint(if (isNext) 0xFFFFFFFF.toInt() else 0xCCFFFFFF.toInt(), 14f * d, face, false)
                fit(un, urduName(p.first), colW - 6f * d)
                drawAt(c, urduName(p.first), x + colW / 2f, top + 13f * d, un, 1, "\u0639")
                val tt = paint(if (isNext) 0xFFFFFFFF.toInt() else 0xAAFFFFFF.toInt(), 10f * d, null, true)
                fit(tt, p.third, colW - 6f * d)
                drawAt(c, p.third, x + colW / 2f, top + 30f * d, tt, 1, "0")
            }
        }
    }

    // --------------------------------------------------------------- slate list
    private fun slate(ctx: Context, c: Canvas, w: Int, h: Int, d: Float, n: NextPrayer) {
        bg(c, w, h, d, 0xFF1D2634.toInt(), 0xFF0C1118.toInt())
        val wf = w.toFloat()
        val hf = h.toFloat()
        val pad = 14f * d
        val face = urdu(ctx)
        val accent = 0xFF60A5FA.toInt()
        val leftW = wf * 0.40f

        // left: countdown
        val lcx = pad + leftW / 2f
        val lab = paint(0xFF8B93A1.toInt(), 9f * d, null, true)
        lab.letterSpacing = 0.12f
        drawAt(c, "NEXT PRAYER", lcx, pad + 6f * d, lab, 1, "N")
        val t = hm(n)
        val tp = paint(0xFFFFFFFF.toInt(), min(hf * 0.30f, 46f * d), Typeface.create("sans-serif-condensed", Typeface.BOLD), true)
        val ts = two(t.first) + ":" + two(t.second)
        fit(tp, ts, leftW)
        drawAt(c, ts, lcx, hf * 0.42f, tp, 1, "8")
        val sp = paint(0xFF8B93A1.toInt(), 9f * d, null, false)
        drawAt(c, "hours : minutes", lcx, hf * 0.42f + tp.textSize * 0.55f, sp, 1, "h")
        val np = paint(accent, 17f * d, null, true)
        fit(np, n.name, leftW)
        drawAt(c, n.name, lcx - 14f * d, hf - pad - 14f * d, np, 1, "A")
        val up = paint(accent, 19f * d, face, false)
        val nw = np.measureText(n.name)
        drawAt(c, urduName(n.name), lcx + nw / 2f + 6f * d, hf - pad - 14f * d, up, 0, "\u0639")

        // divider
        val dv = Paint()
        dv.color = 0x22FFFFFF
        c.drawRect(pad + leftW + 4f * d, pad, pad + leftW + 5f * d, hf - pad, dv)

        // right: schedule
        val rx = pad + leftW + 12f * d
        val rr = wf - pad
        val rowH = (hf - 2f * pad) / 5f
        for (i in 0..4) {
            val p = n.all[i]
            val isNext = p.first == n.name
            val top = pad + i * rowH
            if (isNext) {
                val pill = Paint(Paint.ANTI_ALIAS_FLAG)
                pill.color = al(accent, 0x33)
                c.drawRoundRect(RectF(rx, top + 1.5f * d, rr, top + rowH - 1.5f * d), 9f * d, 9f * d, pill)
            }
            val cy = top + rowH / 2f
            val col = if (isNext) 0xFFFFFFFF.toInt() else 0xFFB6BDC9.toInt()
            val lp = paint(col, min(11.5f * d, rowH * 0.42f), null, isNext)
            drawAt(c, p.first, rx + 9f * d, cy, lp, 0, "A")
            val upn = paint(if (isNext) accent else col, min(15f * d, rowH * 0.66f), face, false)
            drawAt(c, urduName(p.first), rx + (rr - rx) * 0.56f, cy, upn, 1, "\u0639")
            val tpp = paint(col, min(11f * d, rowH * 0.42f), null, true)
            fit(tpp, p.third, (rr - rx) * 0.34f)
            drawAt(c, p.third, rr - 9f * d, cy, tpp, 2, "0")
        }
    }

    // ------------------------------------------------------------------ minimal
    private fun minimal(ctx: Context, c: Canvas, w: Int, h: Int, d: Float, n: NextPrayer) {
        bg(c, w, h, d, 0xFF14161B.toInt(), 0xFF000000.toInt())
        val wf = w.toFloat()
        val hf = h.toFloat()
        val pad = 11f * d
        val face = urdu(ctx)
        val np = paint(0xFF8B93A1.toInt(), min(12f * d, hf * 0.16f), null, true)
        np.letterSpacing = 0.08f
        drawAt(c, n.name.uppercase(), pad, pad + 6f * d, np, 0, "A")
        val up = paint(0xFF34D399.toInt(), min(16f * d, hf * 0.22f), face, false)
        drawAt(c, urduName(n.name), wf - pad, pad + 7f * d, up, 2, "\u0639")
        val t = hm(n)
        val tp = paint(0xFFFFFFFF.toInt(), hf * 0.40f, Typeface.create("sans-serif-condensed", Typeface.BOLD), true)
        val ts = two(t.first) + ":" + two(t.second)
        fit(tp, ts, wf - 2f * pad)
        drawAt(c, ts, wf / 2f, hf * 0.54f, tp, 1, "8")
        val bp = paint(0xFF34D399.toInt(), min(11f * d, hf * 0.15f), null, true)
        drawAt(c, "at " + n.timeText, wf / 2f, hf - pad - 2f * d, bp, 1, "a")
    }
}
''')

w(PKG + 'Refresher.kt', r'''package com.gujrat.prayerwidget

import android.Manifest
import android.app.AlarmManager
import android.app.Notification
import android.app.NotificationChannel
import android.app.NotificationManager
import android.app.PendingIntent
import android.appwidget.AppWidgetManager
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageManager
import android.content.res.Configuration
import android.os.Build
import android.widget.RemoteViews
import androidx.core.app.NotificationCompat
import androidx.core.content.ContextCompat
import java.util.Calendar

data class NextPrayer(
    val name: String,
    val timeText: String,
    val totalSecs: Long,
    val all: List<Triple<String, Int, String>>
)

object Refresher {
    private const val CHANNEL = "prayer_countdown"
    private const val NOTIF_ID = 4101
    private const val PREFS = "prayer_prefs"

    fun next(): NextPrayer {
        val cal = Calendar.getInstance()
        val prayers = PrayerCalc.calcPrayerTimes(cal)
        val now = cal.get(Calendar.HOUR_OF_DAY) * 60 + cal.get(Calendar.MINUTE)
        val sec = cal.get(Calendar.SECOND)
        var next = prayers[0]
        var diff = Int.MAX_VALUE
        for (p in prayers) {
            val d = p.second - now
            if (d > 0 && d < diff) {
                diff = d
                next = p
            }
        }
        if (diff == Int.MAX_VALUE) {
            next = prayers[0]
            diff = 1440 - now + prayers[0].second
        }
        return NextPrayer(next.first, next.third, (diff * 60 - sec).toLong(), prayers)
    }

    /** Draws the widget for its real on-screen size, so it is sharp at any size. */
    fun canvasViews(ctx: Context, mgr: AppWidgetManager, id: Int, style: Int): RemoteViews {
        val opts = mgr.getAppWidgetOptions(id)
        val land = ctx.resources.configuration.orientation == Configuration.ORIENTATION_LANDSCAPE
        var wDp = if (land) opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_WIDTH, 0)
        else opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_WIDTH, 0)
        var hDp = if (land) opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MIN_HEIGHT, 0)
        else opts.getInt(AppWidgetManager.OPTION_APPWIDGET_MAX_HEIGHT, 0)
        val def = WidgetRenderer.defaultSize(style)
        if (wDp <= 0) wDp = def.first
        if (hDp <= 0) hDp = def.second

        val density = ctx.resources.displayMetrics.density
        var wPx = (wDp * density).toInt()
        var hPx = (hDp * density).toInt()
        val maxPixels = 1200000
        if (wPx.toLong() * hPx > maxPixels) {
            val k = Math.sqrt(maxPixels.toDouble() / (wPx.toDouble() * hPx.toDouble()))
            wPx = (wPx * k).toInt()
            hPx = (hPx * k).toInt()
        }
        if (wPx < 50) wPx = 50
        if (hPx < 50) hPx = 50
        val d = wPx.toFloat() / wDp.toFloat()

        val bmp = WidgetRenderer.render(ctx, style, wPx, hPx, d)
        val v = RemoteViews(ctx.packageName, R.layout.widget_canvas)
        v.setImageViewBitmap(R.id.widget_img, bmp)
        val pi = PendingIntent.getActivity(
            ctx, 0, Intent(ctx, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        v.setOnClickPendingIntent(R.id.widget_root, pi)
        return v
    }

    fun all(ctx: Context) {
        val mgr = AppWidgetManager.getInstance(ctx)
        val list = listOf<Pair<Class<*>, Int>>(
            Pair(FlipDarkWidget::class.java, WidgetRenderer.FLIP_DARK),
            Pair(FlipGoldWidget::class.java, WidgetRenderer.FLIP_GOLD),
            Pair(EmeraldWidget::class.java, WidgetRenderer.EMERALD),
            Pair(SlateWidget::class.java, WidgetRenderer.SLATE),
            Pair(MinimalWidget::class.java, WidgetRenderer.MINIMAL)
        )
        for (item in list) {
            val ids = mgr.getAppWidgetIds(ComponentName(ctx, item.first))
            for (id in ids) mgr.updateAppWidget(id, canvasViews(ctx, mgr, id, item.second))
        }
        showCountdownNotification(ctx)
        scheduleTick(ctx)
    }

    // Wake up once a minute so the next-prayer name and flip digits never get stuck
    fun scheduleTick(ctx: Context) {
        val am = ctx.getSystemService(Context.ALARM_SERVICE) as AlarmManager
        val at = (System.currentTimeMillis() / 60000 + 1) * 60000 + 1000
        val pi = PendingIntent.getBroadcast(
            ctx, 77, Intent(ctx, TickReceiver::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        am.setAndAllowWhileIdle(AlarmManager.RTC, at, pi)
    }

    // ---- lock-screen countdown (a live notification) ----
    fun notificationEnabled(ctx: Context): Boolean =
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).getBoolean("notif", true)

    fun setNotificationEnabled(ctx: Context, on: Boolean) {
        ctx.getSharedPreferences(PREFS, Context.MODE_PRIVATE).edit().putBoolean("notif", on).apply()
        showCountdownNotification(ctx)
    }

    fun showCountdownNotification(ctx: Context) {
        val nm = ctx.getSystemService(Context.NOTIFICATION_SERVICE) as NotificationManager
        val granted = Build.VERSION.SDK_INT < 33 ||
            ContextCompat.checkSelfPermission(ctx, Manifest.permission.POST_NOTIFICATIONS) == PackageManager.PERMISSION_GRANTED
        if (!notificationEnabled(ctx) || !granted) {
            nm.cancel(NOTIF_ID)
            return
        }
        val ch = NotificationChannel(CHANNEL, "Prayer countdown", NotificationManager.IMPORTANCE_LOW)
        ch.setShowBadge(false)
        ch.lockscreenVisibility = Notification.VISIBILITY_PUBLIC
        nm.createNotificationChannel(ch)

        val n = next()
        val urdu = PrayerCalc.URDU[n.name] ?: ""
        val open = PendingIntent.getActivity(
            ctx, 1, Intent(ctx, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        val notif = NotificationCompat.Builder(ctx, CHANNEL)
            .setSmallIcon(android.R.drawable.ic_menu_recent_history)
            .setContentTitle("Next: ${n.name} $urdu  (${n.timeText})")
            .setContentText("Gujrat")
            .setWhen(System.currentTimeMillis() + n.totalSecs * 1000)
            .setUsesChronometer(true)
            .setChronometerCountDown(true)
            .setShowWhen(true)
            .setOngoing(true)
            .setOnlyAlertOnce(true)
            .setCategory(NotificationCompat.CATEGORY_STATUS)
            .setVisibility(NotificationCompat.VISIBILITY_PUBLIC)
            .setContentIntent(open)
            .build()
        nm.notify(NOTIF_ID, notif)
    }
}
''')

w(PKG + 'WidgetClasses.kt', r'''package com.gujrat.prayerwidget

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.os.Bundle

abstract class CanvasWidget : AppWidgetProvider() {
    abstract val style: Int

    override fun onEnabled(context: Context) {
        Refresher.scheduleTick(context)
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        for (id in appWidgetIds) {
            appWidgetManager.updateAppWidget(id, Refresher.canvasViews(context, appWidgetManager, id, style))
        }
        Refresher.scheduleTick(context)
        Refresher.showCountdownNotification(context)
    }

    // user resized the widget: redraw for the new size
    override fun onAppWidgetOptionsChanged(
        context: Context,
        appWidgetManager: AppWidgetManager,
        appWidgetId: Int,
        newOptions: Bundle
    ) {
        appWidgetManager.updateAppWidget(appWidgetId, Refresher.canvasViews(context, appWidgetManager, appWidgetId, style))
    }
}

class FlipDarkWidget : CanvasWidget() {
    override val style: Int = WidgetRenderer.FLIP_DARK
}

class FlipGoldWidget : CanvasWidget() {
    override val style: Int = WidgetRenderer.FLIP_GOLD
}

class EmeraldWidget : CanvasWidget() {
    override val style: Int = WidgetRenderer.EMERALD
}

class SlateWidget : CanvasWidget() {
    override val style: Int = WidgetRenderer.SLATE
}

class MinimalWidget : CanvasWidget() {
    override val style: Int = WidgetRenderer.MINIMAL
}

class TickReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        Refresher.all(context)
    }
}

class BootReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) {
        Refresher.all(context)
    }
}
''')

w(PKG + 'MainActivity.kt', r'''package com.gujrat.prayerwidget

import android.Manifest
import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.view.ViewGroup
import android.widget.Button
import android.widget.ImageView
import android.widget.LinearLayout
import android.widget.ScrollView
import android.widget.TextView

class MainActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val density = resources.displayMetrics.density
        val pad = (18 * density).toInt()

        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.setPadding(pad, pad * 2, pad, pad)
        root.setBackgroundColor(0xFF111111.toInt())

        val title = TextView(this)
        title.text = "Prayer Widget"
        title.textSize = 24f
        title.setTextColor(0xFFFFFFFF.toInt())
        root.addView(title)

        val info = TextView(this)
        info.text = "\nWidget lagane ke liye: home screen par khali jagah long-press karein, " +
            "Widgets kholein aur Prayer wale 5 styles mein se chunein. " +
            "Widget ko resize bhi kar sakte hain.\n\n" +
            "Lock screen par countdown dekhne ke liye neeche ON dabayein aur notification allow karein.\n"
        info.textSize = 14f
        info.setTextColor(0xFFCCCCCC.toInt())
        root.addView(info)

        val on = Button(this)
        on.text = "Lock screen countdown ON"
        on.setOnClickListener {
            if (Build.VERSION.SDK_INT >= 33) {
                requestPermissions(arrayOf(Manifest.permission.POST_NOTIFICATIONS), 1)
            }
            Refresher.setNotificationEnabled(this, true)
        }
        root.addView(on)

        val off = Button(this)
        off.text = "Lock screen countdown OFF"
        off.setOnClickListener { Refresher.setNotificationEnabled(this, false) }
        root.addView(off)

        // live previews of the 5 widget styles
        val wPx = resources.displayMetrics.widthPixels - 2 * pad
        val wDp = wPx / density
        for (s in 0..4) {
            val label = TextView(this)
            label.text = "\n" + WidgetRenderer.NAMES[s]
            label.textSize = 14f
            label.setTextColor(0xFF9CA3AF.toInt())
            root.addView(label)

            val def = WidgetRenderer.defaultSize(s)
            val hPx = (def.second * density * (wDp / def.first.toFloat()).coerceAtMost(1.2f)).toInt()
            val bmp = WidgetRenderer.render(this, s, wPx, hPx, density)
            val iv = ImageView(this)
            iv.setImageBitmap(bmp)
            iv.adjustViewBounds = true
            iv.layoutParams = LinearLayout.LayoutParams(ViewGroup.LayoutParams.MATCH_PARENT, ViewGroup.LayoutParams.WRAP_CONTENT)
            root.addView(iv)
        }

        val scroll = ScrollView(this)
        scroll.addView(root)
        setContentView(scroll)
        Refresher.all(this)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        Refresher.all(this)
    }
}
''')
print('Extras done!')
