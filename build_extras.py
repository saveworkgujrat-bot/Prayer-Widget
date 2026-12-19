# Runs AFTER build_widget.py. Adds: 2 flip-clock widgets (5 styles total),
# a launcher screen (needed to grant notification permission),
# lock-screen countdown notification, and a 1-minute refresh so the
# "next prayer" name never gets stuck.
import os

PKG = 'app/src/main/java/com/gujrat/prayerwidget/'
RES = 'app/src/main/res/'
for d in (PKG, RES + 'drawable', RES + 'layout', RES + 'xml'):
    os.makedirs(d, exist_ok=True)

def w(path, text):
    with open(path, 'w', encoding='utf-8') as f:
        f.write(text)

# ---------------------------------------------------------------- drawables
def shape(color, radius, stroke=None):
    st = f'<stroke android:width="1dp" android:color="{stroke}"/>' if stroke else ''
    return ('<?xml version="1.0" encoding="utf-8"?>\n'
            '<shape xmlns:android="http://schemas.android.com/apk/res/android" android:shape="rectangle">'
            f'<solid android:color="{color}"/><corners android:radius="{radius}dp"/>{st}</shape>\n')

w(RES + 'drawable/bg_flip_dark.xml', shape('#111111', 22))
w(RES + 'drawable/card_flip_dark.xml', shape('#2E2E2E', 12))
w(RES + 'drawable/bg_flip_gold.xml', shape('#17120A', 22))
w(RES + 'drawable/card_flip_gold.xml', shape('#33290F', 12, '#55F5C451'))

# ------------------------------------------------------------ flip layouts
NS = 'xmlns:android="http://schemas.android.com/apk/res/android"'

def sched_col(n_id, t_id, urdu, tm, lc, tc):
    return (
        '        <LinearLayout android:layout_width="0dp" android:layout_height="wrap_content" android:layout_weight="1" android:orientation="vertical" android:gravity="center">\n'
        f'            <TextView android:id="@+id/{n_id}" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="{urdu}" android:textColor="{lc}" android:textSize="12sp" android:fontFamily="@font/jameel_noori_nastaleeq"/>\n'
        f'            <TextView android:id="@+id/{t_id}" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="{tm}" android:textColor="{tc}" android:textSize="10sp" android:textStyle="bold"/>\n'
        '        </LinearLayout>\n')

def card(i, cardbg, digit, line):
    return (
        f'            <FrameLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:layout_margin="3dp" android:background="@drawable/{cardbg}">\n'
        f'                <TextView android:id="@+id/{i}" android:layout_width="match_parent" android:layout_height="match_parent" android:gravity="center" android:text="0" android:textColor="{digit}" android:textSize="46sp" android:textStyle="bold" android:fontFamily="sans-serif-condensed" android:includeFontPadding="false"/>\n'
        f'                <ImageView android:layout_width="match_parent" android:layout_height="1.5dp" android:layout_gravity="center_vertical" android:background="{line}"/>\n'
        '            </FrameLayout>\n')

def flip_layout(bg, cardbg, digit, accent, label):
    cols = ''.join([
        sched_col('fajr_name', 'fajr_time', '\u0641\u062c\u0631', '3:15 AM', '#CCFFFFFF', '#88FFFFFF'),
        sched_col('dhuhr_name', 'dhuhr_time', '\u0638\u06c1\u0631', '12:05 PM', '#CCFFFFFF', '#88FFFFFF'),
        sched_col('asr_name', 'asr_time', '\u0639\u0635\u0631', '5:03 PM', '#CCFFFFFF', '#88FFFFFF'),
        sched_col('maghrib_name', 'maghrib_time', '\u0645\u063a\u0631\u0628', '7:14 PM', '#CCFFFFFF', '#88FFFFFF'),
        sched_col('isha_name', 'isha_time', '\u0639\u0634\u0627\u0621', '8:55 PM', '#CCFFFFFF', '#88FFFFFF'),
    ])
    return (
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<LinearLayout {NS} android:id="@+id/widget_root" android:layout_width="match_parent" android:layout_height="match_parent" android:background="@drawable/{bg}" android:orientation="vertical" android:padding="12dp">\n'
        '    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal" android:gravity="center_vertical">\n'
        '        <TextView android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="NEXT PRAYER" android:textColor="#AAAAAA" android:textSize="9sp"/>\n'
        '        <TextView android:id="@+id/widget_prayer_name" android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginLeft="8dp" android:text="Asr" android:textColor="#FFFFFF" android:textSize="16sp" android:textStyle="bold"/>\n'
        '        <TextView android:id="@+id/widget_prayer_name_urdu" android:layout_width="wrap_content" android:layout_height="wrap_content" android:layout_marginLeft="6dp" android:text="\u0639\u0635\u0631" android:textColor="#FFFFFF" android:textSize="18sp" android:fontFamily="@font/jameel_noori_nastaleeq"/>\n'
        '        <TextView android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:gravity="right" android:id="@+id/widget_location" android:text="Gujrat" android:textColor="' + accent + '" android:textSize="10sp" android:textStyle="bold"/>\n'
        '    </LinearLayout>\n'
        '    <LinearLayout android:layout_width="match_parent" android:layout_height="0dp" android:layout_weight="1" android:layout_marginTop="6dp" android:orientation="horizontal">\n'
        '        <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:layout_marginRight="6dp" android:orientation="horizontal">\n'
        + card('d_h1', cardbg, digit, '#CC000000') + card('d_h2', cardbg, digit, '#CC000000') +
        '        </LinearLayout>\n'
        '        <LinearLayout android:layout_width="0dp" android:layout_height="match_parent" android:layout_weight="1" android:layout_marginLeft="6dp" android:orientation="horizontal">\n'
        + card('d_m1', cardbg, digit, '#CC000000') + card('d_m2', cardbg, digit, '#CC000000') +
        '        </LinearLayout>\n'
        '    </LinearLayout>\n'
        '    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="horizontal">\n'
        f'        <TextView android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:gravity="center" android:text="HOURS" android:textColor="{label}" android:textSize="9sp" android:textStyle="bold"/>\n'
        f'        <TextView android:layout_width="0dp" android:layout_weight="1" android:layout_height="wrap_content" android:gravity="center" android:text="MINUTES" android:textColor="{label}" android:textSize="9sp" android:textStyle="bold"/>\n'
        '    </LinearLayout>\n'
        '    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="6dp" android:orientation="horizontal" android:weightSum="5">\n'
        + cols +
        '    </LinearLayout>\n'
        '    <TextView android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_marginTop="3dp" android:gravity="center" android:text="Prepared by Arslan Aslam Gujrat Police" android:textColor="#66FFFFFF" android:textSize="7sp"/>\n'
        '</LinearLayout>\n')

w(RES + 'layout/widget_layout_flipdark.xml', flip_layout('bg_flip_dark', 'card_flip_dark', '#FFFFFF', '#10B981', '#94A3B8'))
w(RES + 'layout/widget_layout_flipgold.xml', flip_layout('bg_flip_gold', 'card_flip_gold', '#F5C451', '#F5C451', '#B59A5B'))

for name in ('flipdark', 'flipgold'):
    w(RES + f'xml/widget_info_{name}.xml',
      '<?xml version="1.0" encoding="utf-8"?>\n'
      '<appwidget-provider xmlns:android="http://schemas.android.com/apk/res/android"\n'
      '    android:minWidth="250dp" android:minHeight="180dp"\n'
      '    android:targetCellWidth="4" android:targetCellHeight="3"\n'
      '    android:updatePeriodMillis="1800000"\n'
      f'    android:initialLayout="@layout/widget_layout_{name}"\n'
      f'    android:previewLayout="@layout/widget_layout_{name}"\n'
      '    android:resizeMode="horizontal|vertical"\n'
      '    android:widgetCategory="home_screen">\n'
      '</appwidget-provider>\n')

# ----------------------------------------------------------------- manifest
def receiver(cls, label, info):
    return (f'        <receiver android:name=".{cls}" android:exported="true" android:label="{label}">\n'
            '            <intent-filter><action android:name="android.appwidget.action.APPWIDGET_UPDATE" /></intent-filter>\n'
            f'            <meta-data android:name="android.appwidget.provider" android:resource="@xml/{info}" />\n'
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
  + receiver('PrayerWidgetFlipDark', 'Prayer - Flip Dark', 'widget_info_flipdark')
  + receiver('PrayerWidgetFlipGold', 'Prayer - Flip Gold', 'widget_info_flipgold')
  + receiver('PrayerWidgetClassic', 'Prayer - Classic', 'widget_info_classic')
  + receiver('PrayerWidgetGold', 'Prayer - Gold', 'widget_info_gold')
  + receiver('PrayerWidgetSlate', 'Prayer - Slate', 'widget_info_slate') +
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

# ------------------------------------------------------------------- Kotlin
w(PKG + 'Refresher.kt', '''package com.gujrat.prayerwidget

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
            if (d > 0 && d < diff) { diff = d; next = p }
        }
        if (diff == Int.MAX_VALUE) { next = prayers[0]; diff = 1440 - now + prayers[0].second }
        return NextPrayer(next.first, next.third, (diff * 60 - sec).toLong(), prayers)
    }

    // Old 3 styles keep using the existing PrayerCalc.updateViews
    fun legacy(ctx: Context, layout: Int, accent: Int): RemoteViews {
        val v = RemoteViews(ctx.packageName, layout)
        PrayerCalc.updateViews(v, accent, ctx)
        return v
    }

    // New flip-clock styles
    fun flip(ctx: Context, layout: Int, accent: Int): RemoteViews {
        val v = RemoteViews(ctx.packageName, layout)
        val n = next()
        val mins = Math.ceil(n.totalSecs / 60.0).toInt()
        val h = (mins / 60).coerceAtMost(99)
        val m = mins % 60
        v.setTextViewText(R.id.d_h1, (h / 10).toString())
        v.setTextViewText(R.id.d_h2, (h % 10).toString())
        v.setTextViewText(R.id.d_m1, (m / 10).toString())
        v.setTextViewText(R.id.d_m2, (m % 10).toString())
        v.setTextViewText(R.id.widget_prayer_name, n.name)
        v.setTextViewText(R.id.widget_prayer_name_urdu, PrayerCalc.URDU[n.name] ?: "")
        v.setTextViewText(R.id.widget_location, "Gujrat")
        val rows = listOf(
            Triple(R.id.fajr_name, R.id.fajr_time, n.all[0]),
            Triple(R.id.dhuhr_name, R.id.dhuhr_time, n.all[1]),
            Triple(R.id.asr_name, R.id.asr_time, n.all[2]),
            Triple(R.id.maghrib_name, R.id.maghrib_time, n.all[3]),
            Triple(R.id.isha_name, R.id.isha_time, n.all[4])
        )
        for ((nId, tId, p) in rows) {
            val isNext = p.first == n.name
            v.setTextColor(nId, if (isNext) accent else 0xCCFFFFFF.toInt())
            v.setTextColor(tId, if (isNext) accent else 0x88FFFFFF.toInt())
            v.setTextViewText(tId, p.third)
        }
        val pi = PendingIntent.getActivity(
            ctx, 0, Intent(ctx, MainActivity::class.java),
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE
        )
        v.setOnClickPendingIntent(R.id.widget_root, pi)
        return v
    }

    fun all(ctx: Context) {
        val mgr = AppWidgetManager.getInstance(ctx)
        fun upd(cls: Class<*>, build: () -> RemoteViews) {
            for (id in mgr.getAppWidgetIds(ComponentName(ctx, cls))) mgr.updateAppWidget(id, build())
        }
        upd(PrayerWidgetFlipDark::class.java) { flip(ctx, R.layout.widget_layout_flipdark, 0xFF10B981.toInt()) }
        upd(PrayerWidgetFlipGold::class.java) { flip(ctx, R.layout.widget_layout_flipgold, 0xFFF5C451.toInt()) }
        upd(PrayerWidgetClassic::class.java) { legacy(ctx, R.layout.widget_layout_classic, 0xFF10B981.toInt()) }
        upd(PrayerWidgetGold::class.java) { legacy(ctx, R.layout.widget_layout_gold, 0xFFF59E0B.toInt()) }
        upd(PrayerWidgetSlate::class.java) { legacy(ctx, R.layout.widget_layout_slate, 0xFF94A3B8.toInt()) }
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
        if (!notificationEnabled(ctx) || !granted) { nm.cancel(NOTIF_ID); return }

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

w(PKG + 'WidgetClasses.kt', '''package com.gujrat.prayerwidget

import android.appwidget.AppWidgetManager
import android.appwidget.AppWidgetProvider
import android.content.BroadcastReceiver
import android.content.Context
import android.content.Intent
import android.widget.RemoteViews

abstract class BaseWidget : AppWidgetProvider() {
    abstract fun build(ctx: Context): RemoteViews

    override fun onEnabled(context: Context) {
        Refresher.scheduleTick(context)
    }

    override fun onUpdate(context: Context, appWidgetManager: AppWidgetManager, appWidgetIds: IntArray) {
        for (id in appWidgetIds) appWidgetManager.updateAppWidget(id, build(context))
        Refresher.scheduleTick(context)
        Refresher.showCountdownNotification(context)
    }
}

class PrayerWidgetFlipDark : BaseWidget() {
    override fun build(ctx: Context) = Refresher.flip(ctx, R.layout.widget_layout_flipdark, 0xFF10B981.toInt())
}

class PrayerWidgetFlipGold : BaseWidget() {
    override fun build(ctx: Context) = Refresher.flip(ctx, R.layout.widget_layout_flipgold, 0xFFF5C451.toInt())
}

class PrayerWidgetClassic : BaseWidget() {
    override fun build(ctx: Context) = Refresher.legacy(ctx, R.layout.widget_layout_classic, 0xFF10B981.toInt())
}

class PrayerWidgetGold : BaseWidget() {
    override fun build(ctx: Context) = Refresher.legacy(ctx, R.layout.widget_layout_gold, 0xFFF59E0B.toInt())
}

class PrayerWidgetSlate : BaseWidget() {
    override fun build(ctx: Context) = Refresher.legacy(ctx, R.layout.widget_layout_slate, 0xFF94A3B8.toInt())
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

# the old per-widget files / BootReceiver are replaced by WidgetClasses.kt
for old in ('PrayerWidgetClassic.kt', 'PrayerWidgetGold.kt', 'PrayerWidgetSlate.kt', 'BootReceiver.kt'):
    p = PKG + old
    if os.path.exists(p):
        os.remove(p)

w(PKG + 'MainActivity.kt', '''package com.gujrat.prayerwidget

import android.Manifest
import android.app.Activity
import android.os.Build
import android.os.Bundle
import android.view.Gravity
import android.widget.Button
import android.widget.LinearLayout
import android.widget.TextView

class MainActivity : Activity() {

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        val pad = (20 * resources.displayMetrics.density).toInt()

        val root = LinearLayout(this)
        root.orientation = LinearLayout.VERTICAL
        root.gravity = Gravity.CENTER_HORIZONTAL
        root.setPadding(pad, pad * 2, pad, pad)
        root.setBackgroundColor(0xFF111111.toInt())

        val title = TextView(this)
        title.text = "Prayer Widget"
        title.textSize = 24f
        title.setTextColor(0xFFFFFFFF.toInt())
        root.addView(title)

        val info = TextView(this)
        info.text = "\\nWidget lagane ke liye: home screen par khali jagah long-press karein, " +
            "Widgets kholein aur \\"Prayer\\" wale 5 styles mein se chunein.\\n\\n" +
            "Lock screen par countdown dekhne ke liye neeche button dabayein aur notification allow karein."
        info.textSize = 15f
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

        setContentView(root)
        Refresher.all(this)
    }

    override fun onRequestPermissionsResult(requestCode: Int, permissions: Array<out String>, grantResults: IntArray) {
        super.onRequestPermissionsResult(requestCode, permissions, grantResults)
        Refresher.all(this)
    }
}
''')
# android.view.View is not allowed inside widgets; swap the divider for an ImageView
for lay in ('classic', 'gold', 'slate'):
    fp = RES + f'layout/widget_layout_{lay}.xml'
    if os.path.exists(fp):
        t = open(fp, encoding='utf-8').read().replace('<View ', '<ImageView ')
        open(fp, 'w', encoding='utf-8').write(t)
print('Extras done!')
