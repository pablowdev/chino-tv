package com.chinotv.app

import android.app.Activity
import android.app.Application
import android.app.PendingIntent
import android.app.job.JobInfo
import android.app.job.JobParameters
import android.app.job.JobScheduler
import android.app.job.JobService
import android.content.BroadcastReceiver
import android.content.ComponentName
import android.content.Context
import android.content.Intent
import android.content.pm.PackageInstaller
import android.media.AudioManager
import android.net.ConnectivityManager
import android.net.Uri
import android.os.Build
import android.os.Bundle
import android.provider.Settings
import android.util.Log
import androidx.core.content.IntentCompat
import androidx.core.content.pm.PackageInfoCompat
import okhttp3.OkHttpClient
import okhttp3.Request
import okhttp3.Response
import org.json.JSONObject
import java.io.File
import java.io.FileOutputStream
import java.io.IOException
import java.security.MessageDigest
import java.util.concurrent.TimeUnit
import java.util.concurrent.atomic.AtomicBoolean
import java.util.concurrent.atomic.AtomicInteger
import kotlin.concurrent.thread

/**
 * Actualizacion automatica de la app.
 *
 * Mira cual es la ultima version publicada, la baja por Wi-Fi y la instala cuando nadie la esta usando. Android solo acepta una
 * version nueva con la misma firma que la instalada: nadie mas puede mandar un programa por este camino.
 * Desde Android 12, si el usuario permitio una vez que Zimu Subtitler instale sus versiones, no se le pregunta nada. En los anteriores,
 * o sin ese permiso, la app muestra un aviso y Android pide confirmar.
 */
object AppUpdater {
    enum class Stage { NONE, AVAILABLE, DOWNLOADING, READY, INSTALLING, CUT, FAILED }

    data class Release(val version: String, val code: Long, val url: String, val sha256: String, val bytes: Long)

    private const val CHECK_EVERY_MS = 2 * 3_600_000L
    private const val JOB_EVERY_MS = 6 * 3_600_000L
    private const val ASKED_FOR_MS = 10 * 60_000L
    private const val TAG = "ChinoTV"
    private const val JOB_PERIODIC = 1
    private const val JOB_AFTER_USE = 2

    /** Descargas y consultas que la app tiene en marcha: mientras haya alguna no se instala nada. */
    val working = AtomicInteger()

    /** La pantalla de la app se entera por aca de cada cambio. */
    @Volatile var onChange: (() -> Unit)? = null

    @Volatile private var stage = Stage.NONE
    @Volatile private var pct = 0
    @Volatile private var latest: Release? = null
    @Volatile private var askedByUser = false
    @Volatile private var lastCheck = 0L // no se guarda: cada vez que Android arranca la app de cero, se mira de nuevo
    private var attached = false
    private val openScreens = AtomicInteger()
    private val refreshing = AtomicBoolean()
    private val http by lazy {
        OkHttpClient.Builder().connectTimeout(15, TimeUnit.SECONDS).readTimeout(20, TimeUnit.SECONDS).build()
    }

    // ---- Lo que ve la pantalla
    fun installedName(ctx: Context): String = ctx.packageManager.getPackageInfo(ctx.packageName, 0).versionName ?: ""

    fun stateJson(ctx: Context): JSONObject = JSONObject().apply {
        put("version", installedName(ctx))
        put("latest", latest?.version ?: "")
        put("mb", (latest?.bytes ?: 0L) / 1_000_000)
        put("stage", stage.name.lowercase())
        put("pct", pct)
        put("asked", askedByUser)
        put("auto", canInstallAlone(ctx))
        put("can_ask", Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && !allowed(ctx))
    }

    private fun set(next: Stage) {
        stage = next
        onChange?.invoke()
    }

    // ---- Cuando la app se abre y se cierra
    fun attach(app: Application) {
        if (attached) return
        attached = true
        app.registerActivityLifecycleCallbacks(object : Application.ActivityLifecycleCallbacks {
            override fun onActivityStarted(activity: Activity) { openScreens.incrementAndGet() }
            override fun onActivityStopped(activity: Activity) { openScreens.decrementAndGet() }
            override fun onActivityCreated(activity: Activity, savedInstanceState: Bundle?) {}
            override fun onActivityResumed(activity: Activity) {}
            override fun onActivityPaused(activity: Activity) {}
            override fun onActivitySaveInstanceState(activity: Activity, outState: Bundle) {}
            override fun onActivityDestroyed(activity: Activity) {}
        })
        schedule(app, JOB_PERIODIC) {
            setPeriodic(JOB_EVERY_MS) // para que se actualice aunque pasen dias sin abrirla
            setRequiredNetworkType(JobInfo.NETWORK_TYPE_UNMETERED)
        }
    }

    fun onOpen(activity: Activity) {
        val ctx = activity.applicationContext
        val now = System.currentTimeMillis()
        val asked = prefs(ctx).getLong("asked_at", 0)
        if (asked != 0L) prefs(ctx).edit().remove("asked_at").apply()
        if (now - asked in 0 until ASKED_FOR_MS && allowed(ctx)) {
            update(activity) // volvio de dar el permiso: sigue con lo que habia pedido
            return
        }
        askedByUser = false
        onChange?.invoke()
        if (now - lastCheck !in 0 until CHECK_EVERY_MS || stage == Stage.AVAILABLE) {
            thread { if (refresh(ctx, byUser = false) && openScreens.get() <= 0) onLeave(ctx) } // la cerro mientras se bajaba
        }
    }

    fun onLeave(ctx: Context) {
        if (stage != Stage.READY || !canInstallAlone(ctx)) return
        schedule(ctx, JOB_AFTER_USE) { // si a los 5 minutos nadie la volvio a abrir, se instala
            setMinimumLatency(5 * 60_000L)
            setRequiredNetworkType(JobInfo.NETWORK_TYPE_ANY)
        }
    }

    private fun schedule(ctx: Context, id: Int, options: JobInfo.Builder.() -> Unit) {
        val jobs = ctx.getSystemService(Context.JOB_SCHEDULER_SERVICE) as JobScheduler
        if (id == JOB_PERIODIC && jobs.getPendingJob(id) != null) return
        try {
            jobs.schedule(JobInfo.Builder(id, ComponentName(ctx, UpdateJob::class.java)).apply(options).build())
        } catch (_: Exception) { // sin esto igual se busca cada vez que se abre la app
        }
    }

    // ---- Buscar y bajar
    /** Busca la ultima version y la baja si se puede. Devuelve true cuando quedo lista para instalar. */
    fun refresh(ctx: Context, byUser: Boolean): Boolean {
        if (stage == Stage.INSTALLING || !refreshing.compareAndSet(false, true)) return false
        try {
            val release = get(BuildConfig.UPDATE_URL) { parse(it.body!!.string()) }
            lastCheck = System.currentTimeMillis()
            val installed = PackageInfoCompat.getLongVersionCode(ctx.packageManager.getPackageInfo(ctx.packageName, 0))
            if (release.code <= installed) {
                latest = null
                folder(ctx).deleteRecursively() // la que se acaba de instalar ya no hace falta
                set(Stage.NONE)
                return false
            }
            latest = release
            val file = apk(ctx, release)
            if (file.length() != release.bytes) {
                val network = ctx.getSystemService(Context.CONNECTIVITY_SERVICE) as ConnectivityManager
                val free = { byUser || !network.isActiveNetworkMetered }
                if (!free()) {
                    set(Stage.AVAILABLE)
                    return false
                }
                download(release, file, free)
            }
            set(Stage.READY)
            return true
        } catch (e: Exception) { // sin internet, o se corto: se prueba otra vez mas tarde
            Log.w(TAG, "No pude buscar o bajar la version nueva", e)
            val known = latest
            if (known != null && apk(ctx, known).length() == known.bytes) { // ya estaba bajada: se puede instalar igual
                set(Stage.READY)
                return true
            }
            if (known != null && File(apk(ctx, known).path + ".part").exists()) lastCheck = 0 // quedo a medias: sigue la proxima vez que se abra
            set(if (known != null && byUser) Stage.CUT else Stage.NONE) // si nadie la pidio, no molesta
            return false
        } finally {
            refreshing.set(false)
        }
    }

    /** Lo publicado es {"datos": "<json>", "firma": "..."}; la firma es para la PC, aca alcanza con la del APK. */
    private fun parse(text: String): Release {
        val app = JSONObject(JSONObject(text).getString("datos")).let { it.getJSONObject("android").put("version", it.getString("version")) }
        return Release(app.getString("version"), app.getLong("code"), app.getString("url"), app.getString("sha256"), app.getLong("bytes"))
    }

    private fun <T> get(url: String, from: Long = 0, use: (Response) -> T): T {
        val request = Request.Builder().url(url).header("User-Agent", "ChinoTV")
        if (from > 0) request.header("Range", "bytes=$from-")
        return http.newCall(request.build()).execute().use {
            if (!it.isSuccessful) throw IOException("HTTP ${it.code}")
            use(it)
        }
    }

    private fun folder(ctx: Context) = File(ctx.cacheDir, "actualizacion")

    private fun apk(ctx: Context, release: Release) = File(folder(ctx), "${release.code}.apk")

    private fun download(release: Release, target: File, mayContinue: () -> Boolean) {
        pct = 0
        set(Stage.DOWNLOADING)
        val part = File(target.path + ".part")
        target.parentFile!!.mkdirs()
        target.parentFile!!.listFiles()?.forEach { if (it != part) it.delete() } // versiones que no se llegaron a instalar
        fetchAll(release.url, part, release.bytes, mayContinue) { done ->
            val now = (done * 100 / release.bytes).toInt()
            if (now !in pct until pct + 2) {
                pct = now
                onChange?.invoke()
            }
        }
        if (sha256(part) != release.sha256 || !part.renameTo(target)) {
            part.delete()
            throw IOException("lo que se bajo no es lo que se publico")
        }
    }

    /** Baja un archivo completo. Si se corta sigue desde donde quedo, tambien si se corto otro dia. */
    fun fetchAll(
        url: String, part: File, bytes: Long, mayContinue: () -> Boolean = { true }, pauseMs: Long = 2_000, onProgress: (Long) -> Unit = {}
    ) {
        var error: IOException? = null
        var stuck = 0
        for (attempt in 1..12) {
            if (part.length() >= bytes || stuck == 3 || !mayContinue()) break
            if (error != null) Thread.sleep(pauseMs)
            val before = part.length()
            error = try {
                fetch(url, part, bytes, onProgress)
                null
            } catch (e: IOException) {
                e
            }
            stuck = if (part.length() > before) 0 else stuck + 1
        }
        if (part.length() < bytes) throw error ?: IOException("no llego completo")
    }

    private fun fetch(url: String, part: File, bytes: Long, onProgress: (Long) -> Unit) = get(url, part.length()) { r ->
        val follows = r.code == 206 // 200: la pagina no sabe seguir y lo manda desde el principio
        var done = if (follows) part.length() else 0L
        val input = r.body!!.byteStream()
        FileOutputStream(part, follows).use { out ->
            val buffer = ByteArray(1 shl 16)
            while (true) {
                val n = input.read(buffer)
                if (n < 0) break
                out.write(buffer, 0, n)
                done += n
                if (done > bytes) break // no es lo que se publico: la huella no va a coincidir
                onProgress(done)
            }
        }
    }

    fun sha256(file: File): String {
        val digest = MessageDigest.getInstance("SHA-256")
        file.inputStream().use { input ->
            val buffer = ByteArray(1 shl 16)
            while (true) {
                val n = input.read(buffer)
                if (n < 0) break
                digest.update(buffer, 0, n)
            }
        }
        return digest.digest().joinToString("") { "%02x".format(it) }
    }

    // ---- Instalar
    private fun prefs(ctx: Context) = ctx.getSharedPreferences("chinotv_update", Context.MODE_PRIVATE)

    /** El usuario ya permitio (una sola vez, en los ajustes de Android) que Zimu Subtitler instale sus versiones. */
    private fun allowed(ctx: Context) = Build.VERSION.SDK_INT < Build.VERSION_CODES.O || ctx.packageManager.canRequestPackageInstalls()

    private fun canInstallAlone(ctx: Context) = Build.VERSION.SDK_INT >= Build.VERSION_CODES.S && allowed(ctx) &&
        prefs(ctx).getLong("needs_tap", 0) != (latest?.code ?: -1L)

    /** En segundo plano: solo si no hay nada abierto, sonando ni bajando. */
    fun installAlone(ctx: Context) {
        val audio = ctx.getSystemService(Context.AUDIO_SERVICE) as AudioManager
        if (canInstallAlone(ctx) && openScreens.get() <= 0 && working.get() <= 0 && !audio.isMusicActive && claimInstall()) install(ctx)
    }

    /** El boton y la tarea de fondo pueden llegar a la vez: instala uno solo. */
    @Synchronized private fun claimInstall(): Boolean {
        if (stage != Stage.READY) return false
        set(Stage.INSTALLING)
        return true
    }

    /** El usuario toco el boton: pide el permiso si falta, baja la version si falta y la instala. */
    fun update(activity: Activity) {
        val ctx = activity.applicationContext
        askedByUser = true
        if (!allowed(ctx)) {
            // Android cierra la app cuando le dan este permiso: queda escrito que lo pidio, para seguir al volver
            prefs(ctx).edit().putLong("asked_at", System.currentTimeMillis()).commit()
            try {
                activity.startActivity(Intent(Settings.ACTION_MANAGE_UNKNOWN_APP_SOURCES, Uri.parse("package:${ctx.packageName}")))
            } catch (_: Exception) {
                askedByUser = false
                set(Stage.FAILED)
            }
            return
        }
        thread {
            onChange?.invoke()
            while (refreshing.get()) Thread.sleep(200) // ya se estaba bajando sola: termina esa y sigue
            if ((stage == Stage.READY || refresh(ctx, byUser = true)) && claimInstall()) {
                Thread.sleep(2_000) // para que se llegue a leer que la app se va a cerrar
                install(ctx)
            }
            askedByUser = false
            onChange?.invoke()
        }
    }

    private fun install(ctx: Context) {
        val release = latest ?: return
        val installer = ctx.packageManager.packageInstaller
        var id = 0
        try {
            val file = apk(ctx, release)
            val params = PackageInstaller.SessionParams(PackageInstaller.SessionParams.MODE_FULL_INSTALL)
            params.setAppPackageName(ctx.packageName)
            params.setSize(file.length())
            if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) {
                params.setRequireUserAction(PackageInstaller.SessionParams.USER_ACTION_NOT_REQUIRED)
            }
            id = installer.createSession(params)
            installer.openSession(id).use { session ->
                session.openWrite("chino-tv", 0, file.length()).use { out ->
                    file.inputStream().use { it.copyTo(out, 1 shl 16) }
                    session.fsync(out)
                }
                val mutable = if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) PendingIntent.FLAG_MUTABLE else 0
                val result = PendingIntent.getBroadcast(
                    ctx, id, Intent(ctx, UpdateReceiver::class.java), PendingIntent.FLAG_UPDATE_CURRENT or mutable
                )
                session.commit(result.intentSender) // si sale bien, Android cierra la app para cambiarla
            }
        } catch (e: Exception) {
            Log.w(TAG, "No pude instalar la version nueva", e)
            if (id != 0) try { installer.abandonSession(id) } catch (_: Exception) {}
            needsTap(ctx, Stage.FAILED)
        }
    }

    private fun needsTap(ctx: Context, next: Stage) {
        prefs(ctx).edit().putLong("needs_tap", latest?.code ?: 0).apply()
        set(next)
    }

    /** Lo que contesta Android despues de pedirle que instale. */
    fun onResult(ctx: Context, intent: Intent) {
        val status = intent.getIntExtra(PackageInstaller.EXTRA_STATUS, PackageInstaller.STATUS_FAILURE)
        Log.i(TAG, "Android contesto $status al instalar: ${intent.getStringExtra(PackageInstaller.EXTRA_STATUS_MESSAGE)}")
        when (status) {
            PackageInstaller.STATUS_SUCCESS -> Unit
            PackageInstaller.STATUS_PENDING_USER_ACTION -> {
                val confirm = IntentCompat.getParcelableExtra(intent, Intent.EXTRA_INTENT, Intent::class.java)
                if (openScreens.get() > 0 && confirm != null) {
                    ctx.startActivity(confirm.addFlags(Intent.FLAG_ACTIVITY_NEW_TASK))
                } else { // en segundo plano no se puede preguntar nada: queda el aviso para cuando se abra la app
                    try {
                        ctx.packageManager.packageInstaller.abandonSession(intent.getIntExtra(PackageInstaller.EXTRA_SESSION_ID, 0))
                    } catch (_: Exception) {
                    }
                    needsTap(ctx, Stage.READY)
                }
            }
            PackageInstaller.STATUS_FAILURE_ABORTED -> needsTap(ctx, Stage.READY) // toco Cancelar
            else -> needsTap(ctx, Stage.FAILED)
        }
    }
}

class UpdateReceiver : BroadcastReceiver() {
    override fun onReceive(context: Context, intent: Intent) = AppUpdater.onResult(context.applicationContext, intent)
}

class UpdateJob : JobService() {
    override fun onStartJob(params: JobParameters): Boolean {
        thread {
            try {
                if (AppUpdater.refresh(applicationContext, byUser = false)) AppUpdater.installAlone(applicationContext)
            } finally {
                jobFinished(params, false)
            }
        }
        return true
    }

    override fun onStopJob(params: JobParameters) = false
}
