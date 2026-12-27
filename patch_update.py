from pathlib import Path

# 3.7: QR insufficient-balance status is relayed to the cashier.
source = r'''package com.ahmo18.mobilcuzdan

import android.app.Activity
import android.os.Bundle
import android.graphics.Typeface
import android.graphics.Color
import android.view.Gravity
import android.widget.*
import com.google.mlkit.vision.codescanner.GmsBarcodeScanning
import org.json.JSONObject
import org.json.JSONArray
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.time.Instant
import kotlin.concurrent.thread


private class ParticleGradientDrawable : android.graphics.drawable.Drawable() {
    private val paint = android.graphics.Paint(android.graphics.Paint.ANTI_ALIAS_FLAG)
    // x, başlangıç y konumu, boyut, yukarı çıkış hızı
    private val particles = arrayOf(
        floatArrayOf(.08f,.08f,2.2f,.035f), floatArrayOf(.22f,.16f,1.4f,.050f),
        floatArrayOf(.81f,.10f,2.0f,.040f), floatArrayOf(.93f,.23f,1.3f,.055f),
        floatArrayOf(.12f,.38f,1.5f,.045f), floatArrayOf(.72f,.32f,2.4f,.032f),
        floatArrayOf(.89f,.49f,1.8f,.048f), floatArrayOf(.31f,.57f,1.2f,.060f),
        floatArrayOf(.06f,.72f,2.0f,.038f), floatArrayOf(.64f,.68f,1.5f,.052f),
        floatArrayOf(.84f,.81f,2.2f,.034f), floatArrayOf(.42f,.91f,1.4f,.058f),
        floatArrayOf(.18f,.96f,1.8f,.043f), floatArrayOf(.96f,.94f,1.3f,.050f)
    )
    private val frame = Runnable { invalidateSelf() }
    private var animating = true
    private var startTime = android.os.SystemClock.uptimeMillis()

    override fun draw(canvas: android.graphics.Canvas) {
        val b = bounds
        val w = b.width().toFloat().coerceAtLeast(1f)
        val h = b.height().toFloat().coerceAtLeast(1f)
        val t = (android.os.SystemClock.uptimeMillis() - startTime) / 1000.0
        paint.shader = android.graphics.LinearGradient(0f,0f,0f,h,
            intArrayOf(Color.rgb(38,105,238),Color.rgb(23,58,157),Color.rgb(8,22,72)),
            floatArrayOf(0f,.52f,1f),android.graphics.Shader.TileMode.CLAMP)
        canvas.drawRect(b,paint)
        paint.shader = null

        particles.forEachIndexed { i,p ->
            // Her parçacık sabit bir x çizgisinde yalnızca yukarı çıkar; üstten çıkınca alttan başlar.
            val travel = (t * p[3]) % 1.12
            var y = p[1] - travel.toFloat()
            if (y < -0.06f) y += 1.12f
            val alpha = if (i % 3 == 0) 112 else 82
            paint.color = Color.argb(alpha,255,255,255)
            val size = p[2] * w * .01f
            val cx = b.left + w * p[0]
            val cy = b.top + h * y
            canvas.drawRect(cx-size,cy-size,cx+size,cy+size,paint)
        }
        if (animating && isVisible) scheduleSelf(frame, android.os.SystemClock.uptimeMillis() + 16L)
    }

    override fun setVisible(visible: Boolean, restart: Boolean): Boolean {
        val changed = super.setVisible(visible, restart)
        animating = visible
        if (visible) {
            if (restart) startTime = android.os.SystemClock.uptimeMillis()
            invalidateSelf()
        } else unscheduleSelf(frame)
        return changed
    }

    override fun setAlpha(alpha:Int) { paint.alpha=alpha }
    override fun setColorFilter(filter:android.graphics.ColorFilter?) { paint.colorFilter=filter }
    override fun getOpacity():Int = android.graphics.PixelFormat.OPAQUE
}

class MainActivity : Activity() {
    private var idToken: String? = null
    private var firebaseUid: String? = null
    private var accountEmail: String? = null
    private var refreshToken: String? = null
    private var cardUid: String? = null
    private var cardDocument: String? = null
    private var currentBalance = 0.0
    private var isAdmin = false
    private var isCashier = false
    private lateinit var root: LinearLayout
    private val purple = Color.rgb(0, 150, 160)
    private val dark = Color.rgb(19, 35, 48)
    private val bg = Color.rgb(239, 248, 248)
    private val apiBase get() = "https://firestore.googleapis.com/v1/projects/" + BuildConfig.FIREBASE_PROJECT_ID + "/databases/(default)/documents"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        restoreSession()
    }

    private fun saveSession(email: String, token: String) {
        getSharedPreferences("mobil_cuzdan_session", MODE_PRIVATE).edit()
            .putString("email", email)
            .putString("refresh_token", token)
            .apply()
    }

    private fun clearSession() {
        getSharedPreferences("mobil_cuzdan_session", MODE_PRIVATE).edit().clear().apply()
        refreshToken = null
    }

    private fun restoreSession() {
        val prefs = getSharedPreferences("mobil_cuzdan_session", MODE_PRIVATE)
        val savedRefresh = prefs.getString("refresh_token", null)
        val savedEmail = prefs.getString("email", null)
        if (savedRefresh.isNullOrBlank() || savedEmail.isNullOrBlank()) {
            showLogin()
            return
        }
        baseScreen("Oturum açılıyor")
        note("Kayıtlı güvenli oturum yenileniyor...")
        thread {
            try {
                val connection = URL("https://securetoken.googleapis.com/v1/token?key=" + BuildConfig.FIREBASE_API_KEY)
                    .openConnection() as HttpURLConnection
                connection.requestMethod = "POST"
                connection.connectTimeout = 15000
                connection.readTimeout = 15000
                connection.setRequestProperty("Content-Type", "application/x-www-form-urlencoded")
                connection.doOutput = true
                val body = "grant_type=refresh_token&refresh_token=" + URLEncoder.encode(savedRefresh, "UTF-8")
                connection.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
                val code = connection.responseCode
                val stream = if (code in 200..299) connection.inputStream else connection.errorStream
                val responseText = stream?.bufferedReader()?.use { it.readText() } ?: ""
                connection.disconnect()
                if (code !in 200..299) error("Kayıtlı oturum yenilenemedi.")
                val result = JSONObject(responseText)
                idToken = result.getString("id_token")
                refreshToken = result.optString("refresh_token", savedRefresh)
                firebaseUid = result.optString("user_id")
                accountEmail = savedEmail
                saveSession(savedEmail, refreshToken!!)
                runOnUiThread { loadWallet() }
            } catch (_: Exception) {
                clearSession()
                runOnUiThread { showLogin() }
            }
        }
    }

    private fun panel(color: Int, radius: Float = 22f): android.graphics.drawable.Drawable {
        val outer = android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
            intArrayOf(Color.rgb(174,185,207), Color.WHITE)
        ).apply { cornerRadius = radius }
        val inner = android.graphics.drawable.GradientDrawable(
            android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
            intArrayOf(Color.WHITE, Color.rgb(226,232,244))
        ).apply { cornerRadius = radius - 2f }
        return android.graphics.drawable.LayerDrawable(arrayOf(outer, inner)).apply { setLayerInset(1, 2, 2, 2, 2) }
    }

    private fun baseScreen(title: String) {
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(20, 18, 20, 28)
            // Arka plan ScrollView üzerinde tek kez çizilecek.
            setBackgroundColor(Color.TRANSPARENT)
        }
        val brand = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(17,15,17,15)
            background = android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT,
                intArrayOf(Color.rgb(20,43,54), Color.rgb(24,91,91), Color.rgb(39,130,111))
            ).apply { cornerRadius = 24f }
        }
        brand.addView(TextView(this).apply {
            text = "₺"; textSize = 26f; typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.WHITE); gravity = Gravity.CENTER
            background = panel(Color.argb(45,255,255,255),16f); setPadding(12,5,12,5)
        })
        val brandText = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(12,0,0,0) }
        brandText.addView(TextView(this).apply { text = "MOBİL CÜZDAN"; textSize = 13f; letterSpacing = .12f; typeface = Typeface.DEFAULT_BOLD; setTextColor(Color.WHITE) })
        brandText.addView(TextView(this).apply { text = "Dijital cüzdan deneyimi"; textSize = 11f; setTextColor(Color.rgb(220,239,228)) })
        brand.addView(brandText)
        root.addView(brand, LinearLayout.LayoutParams(-1,-2).apply { bottomMargin = 22 })
        root.addView(TextView(this).apply {
            text = title; textSize = 25f; setTextColor(Color.rgb(31,43,48))
            typeface = Typeface.DEFAULT_BOLD; setPadding(2,0,0,10)
        })
        // Animasyon yalnızca ScrollView arka planında bulunur.
        // Pencere ve decor katmanları sabit renkte kalır; kaydırmada iz oluşmasını önler.
        window.setBackgroundDrawable(android.graphics.drawable.ColorDrawable(Color.rgb(8,22,72)))
        window.decorView.background = android.graphics.drawable.ColorDrawable(Color.rgb(8,22,72))
        setContentView(ScrollView(this).apply {
            isFillViewport = true
            overScrollMode = ScrollView.OVER_SCROLL_NEVER
            // Donanım hızlandırması açık kalsın; yazılımsal çizim kaydırmayı yavaşlatıyordu.
            background = ParticleGradientDrawable()
            addView(root)
        })
    }
    private fun section(title: String) {
        root.addView(TextView(this).apply {
            text = title; textSize = 11f; letterSpacing = .12f
            typeface = Typeface.DEFAULT_BOLD; setTextColor(Color.rgb(40,112,91))
            setPadding(3,22,0,8)
        })
    }
    private fun note(message: String, size: Float = 14f) {
        root.addView(TextView(this).apply {
            text = message; textSize = size; setTextColor(Color.rgb(105,111,108))
            setPadding(3,5,3,5)
        })
    }
    private fun cardBox(message: String, large: Boolean = false) {
        val box = TextView(this).apply {
            text = message; textSize = if (large) 31f else 15f
            typeface = if (large) Typeface.DEFAULT_BOLD else Typeface.DEFAULT
            setTextColor(if (large) Color.WHITE else Color.rgb(39,52,53))
            setPadding(20,if (large) 25 else 17,20,if (large) 25 else 17)
            background = if (large) android.graphics.drawable.GradientDrawable(
                android.graphics.drawable.GradientDrawable.Orientation.TL_BR,
                intArrayOf(Color.rgb(22,67,68),Color.rgb(38,119,91),Color.rgb(91,157,105))
            ).apply { cornerRadius = 24f } else panel(Color.WHITE,19f)
            elevation = 2f
        }
        root.addView(box,LinearLayout.LayoutParams(-1,-2).apply { topMargin=6; bottomMargin=7 })
    }
    private fun field(hint: String, numeric: Boolean = false, password: Boolean = false): EditText {
        return EditText(this).apply {
            this.hint = hint
            textSize = 16f
            setSingleLine(true)
            if (numeric) inputType = android.text.InputType.TYPE_CLASS_NUMBER or android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL
            if (password) inputType = 129
            setPadding(17, 13, 17, 13)
            minHeight = 116
            setTextColor(Color.rgb(39,52,53))
            setHintTextColor(Color.rgb(142,148,139))
            background = panel(Color.WHITE, 15f)
            backgroundTintList = null
            backgroundTintMode = android.graphics.PorterDuff.Mode.CLEAR
            elevation = 1.5f
        }
    }

    private fun button(label: String, action: () -> Unit) {
        val b = Button(this).apply {
            text = label; isAllCaps = false; textSize = 15f
            typeface = Typeface.DEFAULT_BOLD; setTextColor(Color.rgb(255,255,255))
            background = android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(Color.rgb(26,91,82),Color.rgb(54,137,99))).apply { cornerRadius = 17f }; stateListAnimator = null
            elevation = 3f; gravity = Gravity.CENTER
            setPadding(18,8,18,8); minHeight = 56
            setOnClickListener { action() }
        }
        root.addView(b,LinearLayout.LayoutParams(-1,-2).apply { topMargin=5; bottomMargin=5 })
    }
    private fun runTask(work: () -> Unit, done: (Exception?) -> Unit) {
        thread {
            var failure: Exception? = null
            try { work() } catch (e: Exception) { failure = e }
            runOnUiThread { done(failure) }
        }
    }

    private fun showLogin() {
        baseScreen("Hoş geldin")
        cardBox("Cüzdanın, tek ekranda.", true)
        section("HESABINA GİRİŞ YAP")
        note("Firebase hesabınla oturum aç.")
        val email = field("E-posta")
        email.inputType = android.text.InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS or android.text.InputType.TYPE_CLASS_TEXT
        val pass = field("Şifre", password = true)
        root.addView(email, LinearLayout.LayoutParams(-1,116).apply { topMargin=7; bottomMargin=7 })
        root.addView(pass, LinearLayout.LayoutParams(-1,116).apply { topMargin=7; bottomMargin=7 })
        val status = TextView(this).apply { textSize=13f; setTextColor(Color.rgb(205,75,75)); setPadding(3,10,3,4) }
        root.addView(status)
        button("Giriş yap  →") {
            val e=email.text.toString().trim(); val p=pass.text.toString()
            if(e.isBlank() || p.isBlank()){ status.text="E-posta ve şifre gerekli."; return@button }
            status.setTextColor(Color.rgb(0,125,135)); status.text="Hesabın kontrol ediliyor..."
            thread {
                try {
                    val result=firebaseLogin(e,p)
                    idToken=result.getString("idToken")
                    refreshToken=result.getString("refreshToken")
                    accountEmail=e
                    firebaseUid=authUid(idToken!!)
                    if (!refreshToken.isNullOrBlank()) saveSession(e, refreshToken!!)
                    runOnUiThread { loadWallet() }
                } catch(ex:Exception) { runOnUiThread { status.text="Giriş başarısız: "+ex.message } }
            }
        }
        button("Yeni hesap oluştur") { showRegister() }
        note("Mobil Cüzdan",11f)
    }

    private fun showRegister() {
        baseScreen("Hesap oluştur")
        cardBox("Cüzdanını oluştur.", true)
        section("YENİ HESAP BİLGİLERİ")
        val email = field("E-posta")
        email.inputType = android.text.InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS or android.text.InputType.TYPE_CLASS_TEXT
        val rfid = field("RFID kart ID'si (isteğe bağlı)")
        val pass = field("Şifre (en az 6 karakter)", password = true)
        val confirm = field("Şifreyi tekrar gir", password = true)
        listOf(email,rfid,pass,confirm).forEach { root.addView(it, LinearLayout.LayoutParams(-1,116).apply { topMargin=7; bottomMargin=7 }) }
        val status = TextView(this).apply { textSize=13f; setTextColor(Color.rgb(170,65,75)); setPadding(3,10,3,4) }
        root.addView(status)
        button("Hesabı oluştur  →") {
            val e=email.text.toString().trim()
            val cardId=rfid.text.toString().trim().uppercase()
            val p=pass.text.toString()
            val p2=confirm.text.toString()
            if(!e.contains("@") || !e.contains(".")) { status.text="Geçerli bir e-posta adresi gir."; return@button }
            if(cardId.any { it.isWhitespace() }) { status.text="RFID kart ID'sinde boşluk olamaz."; return@button }
            if(p.length < 6) { status.text="Şifre en az 6 karakter olmalı."; return@button }
            if(p != p2) { status.text="Şifreler eşleşmiyor."; return@button }
            status.setTextColor(Color.rgb(0,125,135)); status.text="Hesap oluşturuluyor..."
            thread {
                try {
                    val account = request(
                        "https://identitytoolkit.googleapis.com/v1/accounts:signUp?key=" + BuildConfig.FIREBASE_API_KEY,
                        "POST",
                        JSONObject().put("email",e).put("password",p).put("returnSecureToken",true).toString()
                    )
                    val token=account.getString("idToken")
                    val savedRefresh=account.getString("refreshToken")
                    val auth=account.getString("localId")
                    saveSession(e, savedRefresh)
                    refreshToken=savedRefresh
                    idToken=token
                    accountEmail=e
                    firebaseUid=auth

                    if (cardId.isBlank()) {
                        runOnUiThread { showNoCardScreen() }
                        return@thread
                    }

                    val existing=queryDocs(query("kartlar","uid",cardId,2),token)
                    val linked=existing.firstOrNull { doc ->
                        val fields=doc.optJSONObject("fields") ?: JSONObject()
                        stringValue(fields,"authUid").isNotBlank() || stringValue(fields,"auth").isNotBlank()
                    }
                    if(linked!=null) {
                        request("https://identitytoolkit.googleapis.com/v1/accounts:delete?key="+BuildConfig.FIREBASE_API_KEY,
                            "POST",JSONObject().put("idToken",token).toString())
                        clearSession()
                        throw Exception("Bu RFID kart ID'si zaten başka bir hesaba bağlı.")
                    }
                    val unlinked=existing.firstOrNull()
                    val documentName: String
                    if(unlinked!=null) {
                        documentName=unlinked.optString("name")
                        if(documentName.isBlank()) error("Mevcut kart belgesi okunamadı.")
                        val updates=JSONObject()
                            .put("authUid",strField(auth))
                            .put("auth",strField(auth))
                            .put("email",strField(e))
                        patchFields(documentName,updates,listOf("authUid","auth","email"),token)
                    } else {
                        val fields=JSONObject()
                            .put("uid",strField(cardId))
                            .put("rfid",strField(cardId))
                            .put("authUid",strField(auth))
                            .put("auth",strField(auth))
                            .put("email",strField(e))
                            .put("bakiye",numField(0.0))
                            .put("aktif",JSONObject().put("booleanValue",true))
                            .put("olusturmaTarihi",timeField())
                        val created=request(apiBase+"/kartlar?documentId="+URLEncoder.encode(cardId,"UTF-8"),
                            "POST",JSONObject().put("fields",fields).toString(),token)
                        documentName=created.optString("name",apiBase+"/kartlar/"+cardId)
                    }
                    cardUid=cardId
                    cardDocument=documentName
                    currentBalance=0.0
                    runOnUiThread { loadWallet() }
                } catch(ex:Exception) {
                    runOnUiThread { status.text="Hesap oluşturulamadı: "+ex.message }
                }
            }
        }
        button("←  Giriş ekranına dön") { showLogin() }
        note("RFID kartı olmadan da hesap açabilirsin. Cüzdan özellikleri için daha sonra kart eşleştirilmelidir.",11f)
    }

    private fun showNoCardScreen() {
        baseScreen("Hesabın oluşturuldu")
        cardBox("Hesabın hazır.", true)
        note("Firebase hesabın başarıyla oluşturuldu. Henüz bir RFID kartı bağlanmadığı için cüzdan bakiyesi ve işlemler kullanılamıyor.")
        section("HESAP")
        cardBox(accountEmail ?: "-")
        note("Kart eşleştirmesi daha sonra yönetici tarafından yapılabilir.")
        button("Çıkış yap") { logout() }
    }

    private fun firebaseLogin(email: String, password: String): JSONObject {
        val url = "https://identitytoolkit.googleapis.com/v1/accounts:signInWithPassword?key=" + BuildConfig.FIREBASE_API_KEY
        val body = JSONObject().put("email", email).put("password", password).put("returnSecureToken", true)
        return request(url, "POST", body.toString())
    }

    private fun authUid(token: String): String {
        val result = request(
            "https://identitytoolkit.googleapis.com/v1/accounts:lookup?key=" + BuildConfig.FIREBASE_API_KEY,
            "POST",
            JSONObject().put("idToken", token).toString()
        )
        return result.getJSONArray("users").getJSONObject(0).getString("localId")
    }

    private fun checkUserRole(token: String, email: String): Boolean {
        val normalizedEmail = email.trim().lowercase()
        isCashier = false

        // Sabit hesaplar: baş yönetici ve kasa hesabı.
        if (normalizedEmail == "ceylanahmetseyit@gmail.com") return true
        if (normalizedEmail == "milmetal.sm3@gmail.com") {
            isCashier = true
            return false
        }

        // Rol belgeleri artık e-posta yerine Firebase Authentication UID ile tutulur.
        val auth = firebaseUid?.takeIf { it.isNotBlank() } ?: return false
        return try {
            val path = apiBase + "/kasa_yetkileri/" + URLEncoder.encode(auth, "UTF-8")
            val roleDoc = request(path, "GET", null, token)
            val role = stringValue(roleDoc.optJSONObject("fields") ?: JSONObject(), "rol")
            isCashier = role == "kasa"
            role == "yonetici" || role == "bas_yonetici"
        } catch (_: Exception) {
            false
        }
    }

    private fun sendAdminRequest() {
        val email = accountEmail?.trim()?.lowercase().orEmpty()
        if (email.isBlank()) {
            Toast.makeText(this, "Önce hesabına giriş yap.", Toast.LENGTH_LONG).show()
            return
        }
        runTask({
            val token = idToken ?: error("Oturum bulunamadı.")
            val encodedEmail = URLEncoder.encode(email, "UTF-8")
            val documentUrl = apiBase + "/yonetici_istekleri/" + encodedEmail
            val existing = try {
                request(documentUrl, "GET", null, token)
            } catch (e: Exception) {
                if (e.message?.contains("404") == true || e.message?.contains("NOT_FOUND") == true) null else throw e
            }
            val oldStatus = existing?.let {
                stringValue(it.optJSONObject("fields") ?: JSONObject(), "durum")
            }.orEmpty()
            if (oldStatus == "bekliyor" || oldStatus == "onaylandi") {
                error("Zaten bekleyen veya onaylanmış bir yöneticilik başvurun var.")
            }
            val fields = JSONObject()
                .put("uid", strField(firebaseUid ?: ""))
                .put("email", strField(email))
                .put("durum", strField("bekliyor"))
                .put("tarih", strField(Instant.now().toString()))
            val body = JSONObject().put("fields", fields)
            if (existing == null) {
                request(apiBase + "/yonetici_istekleri?documentId=" + encodedEmail, "POST", body.toString(), token)
            } else {
                val mask = URLEncoder.encode("uid,email,durum,tarih", "UTF-8")
                request(documentUrl + "?updateMask.fieldPaths=" + mask, "PATCH", body.toString(), token)
            }
        }) { error ->
            if (error == null) {
                Toast.makeText(this, "Yöneticilik başvurun gönderildi.", Toast.LENGTH_LONG).show()
            } else {
                Toast.makeText(this, error.message ?: "Başvuru gönderilemedi.", Toast.LENGTH_LONG).show()
            }
        }
    }

    private fun loadWallet() {
        baseScreen("Hesabım")
        note("Cüzdan bilgileri yükleniyor...")
        thread {
            try {
                val token = idToken ?: error("Oturum bulunamadı")
                val auth = firebaseUid ?: authUid(token).also { firebaseUid = it }
                isAdmin = checkUserRole(token, accountEmail ?: "")
                val query = query("kartlar", "authUid", auth, 1)
                val docs = queryDocs(query, token)
                val doc = docs.firstOrNull() ?: error("Bu Firebase hesabına bağlı kart bulunamadı. Kartın authUid alanını kontrol et.")
                val f = doc.optJSONObject("fields") ?: JSONObject()
                cardUid = stringValue(f, "uid")
                cardDocument = doc.optString("name")
                if (cardUid.isNullOrBlank()) error("Kart UID alanı eksik.")
                currentBalance = numberValue(f, "bakiye")
                val history = loadHistory(token, cardUid!!)
                runOnUiThread { showWallet(history) }
            } catch (ex: Exception) {
                runOnUiThread {
                    baseScreen("Hesabım")
                    cardBox("Hesap yüklenemedi")
                    note(ex.message ?: "Bilinmeyen hata")
                    button("Tekrar dene") { loadWallet() }
                    button("Çıkış yap") { logout() }
                }
            }
        }
    }

    private var balanceHidden = false
    private fun makeTile(icon: String, title: String, subtitle: String = "", action: () -> Unit): LinearLayout {
        return LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL; gravity = Gravity.CENTER
            setPadding(8,15,8,15); background = panel(Color.WHITE,19f); elevation = 2f
            addView(TextView(this@MainActivity).apply { text=icon; textSize=25f; gravity=Gravity.CENTER; setTextColor(Color.rgb(103,80,164)) })
            addView(TextView(this@MainActivity).apply { text=title; textSize=13f; typeface=Typeface.DEFAULT_BOLD; gravity=Gravity.CENTER; setTextColor(Color.rgb(25,55,65)); setPadding(0,6,0,0) })
            if(subtitle.isNotBlank()) addView(TextView(this@MainActivity).apply { text=subtitle; textSize=10f; gravity=Gravity.CENTER; setTextColor(Color.rgb(95,125,130)); setPadding(0,3,0,0) })
            setOnClickListener { action() }
        }
    }
    private fun tileRow(i1:String,t1:String,s1:String="",a1:()->Unit,i2:String,t2:String,s2:String="",a2:()->Unit) {
        val row=LinearLayout(this).apply { orientation=LinearLayout.HORIZONTAL }
        row.addView(makeTile(i1,t1,s1,a1),LinearLayout.LayoutParams(0,-2,1f).apply { rightMargin=6 })
        row.addView(makeTile(i2,t2,s2,a2),LinearLayout.LayoutParams(0,-2,1f).apply { leftMargin=6 })
        root.addView(row,LinearLayout.LayoutParams(-1,-2).apply { topMargin=5; bottomMargin=5 })
    }
    private fun metricCard(label: String, value: String, accent: Int): LinearLayout {
        return LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(15,14,15,14)
            background = panel(Color.WHITE,17f)
            elevation = 2f
            addView(TextView(this@MainActivity).apply {
                text=label; textSize=10f; letterSpacing=.08f; typeface=Typeface.DEFAULT_BOLD
                setTextColor(Color.rgb(115,125,150))
            })
            addView(TextView(this@MainActivity).apply {
                text=value; textSize=19f; typeface=Typeface.DEFAULT_BOLD
                setTextColor(accent); setPadding(0,5,0,0)
            })
        }
    }

    private fun bottomNav() {
        val bar=LinearLayout(this).apply { orientation=LinearLayout.HORIZONTAL; gravity=Gravity.CENTER; setPadding(5,8,5,8); background=panel(Color.WHITE,22f); elevation=5f }
        fun item(icon:String,label:String,action:()->Unit) {
            bar.addView(LinearLayout(this).apply {
                orientation=LinearLayout.VERTICAL; gravity=Gravity.CENTER; setPadding(5,5,5,5)
                addView(TextView(this@MainActivity).apply { text=icon; textSize=19f; gravity=Gravity.CENTER; setTextColor(Color.rgb(103,80,164)) })
                addView(TextView(this@MainActivity).apply { text=label; textSize=10f; gravity=Gravity.CENTER; setTextColor(Color.rgb(65,105,110)) })
                setOnClickListener { action() }
            },LinearLayout.LayoutParams(0,-2,1f))
        }
        item("⌂","Ana sayfa") { loadWallet() }
        item("↕","Hareketler") { showHistoryScreen() }
        item("◉","Profil") { showProfile() }
        if(isAdmin) item("⚙","Yönetim") { showAdminPanel() }
        root.addView(bar,LinearLayout.LayoutParams(-1,-2).apply { topMargin=18; bottomMargin=8 })
    }
    private fun showWallet(history: List<TransactionItem>) {
        baseScreen("Merhaba 👋")
        note(when { isAdmin -> "Yönetici hesabı"; isCashier -> "Kasa hesabı"; else -> "Cüzdanına genel bakış" },13f)
        val balanceCard=LinearLayout(this).apply {
            orientation=LinearLayout.VERTICAL; setPadding(21,20,21,20)
            background=panel(Color.WHITE,25f)
            elevation=3f
        }
        val top=LinearLayout(this).apply { orientation=LinearLayout.HORIZONTAL; gravity=Gravity.CENTER_VERTICAL }
        top.addView(TextView(this).apply { text="TOPLAM BAKİYE"; textSize=11f; letterSpacing=.12f; typeface=Typeface.DEFAULT_BOLD; setTextColor(Color.rgb(210,245,240)) },LinearLayout.LayoutParams(0,-2,1f))
        top.addView(TextView(this).apply { text=if(balanceHidden) "◉" else "◎"; textSize=20f; setTextColor(Color.WHITE); setPadding(10,0,4,0); setOnClickListener { balanceHidden=!balanceHidden; showWallet(history) } })
        balanceCard.addView(top)
        balanceCard.addView(TextView(this).apply { text=if(balanceHidden) "•••••• ₺" else String.format("%.2f ₺",currentBalance); textSize=31f; typeface=Typeface.DEFAULT_BOLD; setTextColor(Color.WHITE); setPadding(0,12,0,5) })
        balanceCard.addView(TextView(this).apply { text="Kart UID: "+(cardUid ?: "-"); textSize=10f; setTextColor(Color.rgb(215,248,240)) })
        root.addView(balanceCard,LinearLayout.LayoutParams(-1,-2).apply { topMargin=10; bottomMargin=10 })
        section("HIZLI İŞLEMLER")
        tileRow("⇄","Para gönder","Transfer",{showTransferDialog()},"♡","Bağış yap","Destek ol",{showDonationDialog()})
        button("▦    QR kod ile ödeme yap") { startQrScan() }
        tileRow("₺","Para iste","Bir kullanıcıdan para talep et",{showRequestMoneyDialog()},"⇩","Para istekleri","Gelen talepleri yönet",{showMoneyRequests()})
        if (!isAdmin) button("Yöneticilik iste") { sendAdminRequest() }
        tileRow("↻","Bakiyeyi yenile","Güncel bilgileri al",{loadWallet()},"▤","İşlem geçmişi","Tüm hareketler",{showHistoryScreen()})
        section("HARCAMA ÖZETİ")
        val incomingTotal = history.filter { it.type.contains("Gelen", true) || it.type.contains("artış", true) }.sumOf { it.amount }
        val outgoingTotal = history.filter { it.type.contains("Giden", true) || it.type.contains("Bağış", true) || it.type.contains("azalış", true) }.sumOf { it.amount }
        val summaryRow = LinearLayout(this).apply { orientation = LinearLayout.HORIZONTAL }
        summaryRow.addView(metricCard("GELEN", String.format("%.2f ₺", incomingTotal), Color.rgb(30,145,105)),
            LinearLayout.LayoutParams(0,-2,1f).apply { rightMargin=5 })
        summaryRow.addView(metricCard("GİDEN", String.format("%.2f ₺", outgoingTotal), Color.rgb(215,82,78)),
            LinearLayout.LayoutParams(0,-2,1f).apply { leftMargin=5 })
        root.addView(summaryRow, LinearLayout.LayoutParams(-1,-2).apply { topMargin=4; bottomMargin=5 })
        section("HESABIN")
        tileRow("◉","Profilim","Hesap bilgileri",{showProfile()},if(isAdmin) "⚙" else "♙",if(isAdmin) "Yönetim" else "Hesap",if(isAdmin) "Kullanıcıları yönet" else "Cüzdan bilgileri",{if(isAdmin) showAdminPanel() else showProfile()})
        section("SON İŞLEMLER")
        if(history.isEmpty()) cardBox("Henüz işlem yok. İlk hareketlerin burada görünecek.")
        else {
            history.take(4).forEach { item -> addTransactionCard(item, true) }
            button("Tüm hareketleri görüntüle  →") { showHistoryScreen() }
        }
        button("⇥    Oturumu kapat") { logout() }
        bottomNav()
        note("Mobil Cüzdan",10f)
    }
    private fun addTransactionCard(item: TransactionItem, compact: Boolean) {
        val outgoing = item.type.contains("Giden", true) || item.type.contains("Bağış", true) || item.type.contains("azalış", true)
        val incoming = item.type.contains("Gelen", true) || item.type.contains("artış", true)
        val accent = when {
            item.type.contains("Bağış", true) -> Color.rgb(210, 85, 130)
            outgoing -> Color.rgb(215, 82, 78)
            incoming -> Color.rgb(30, 145, 105)
            else -> Color.rgb(45, 100, 205)
        }
        val icon = if (item.type.contains("Bağış", true)) "♡" else if (outgoing) "↗" else if (incoming) "↙" else "↔"
        val row = LinearLayout(this).apply {
            orientation = LinearLayout.HORIZONTAL
            gravity = Gravity.CENTER_VERTICAL
            setPadding(14, if (compact) 11 else 15, 14, if (compact) 11 else 15)
            background = panel(Color.WHITE, 18f)
            elevation = 2f
        }
        row.addView(TextView(this).apply {
            text = icon; textSize = 22f; gravity = Gravity.CENTER
            setTextColor(accent); background = panel(Color.rgb(239, 244, 255), 13f)
            setPadding(11, 8, 11, 8)
        })
        val details = LinearLayout(this).apply { orientation = LinearLayout.VERTICAL; setPadding(12, 0, 5, 0) }
        details.addView(TextView(this).apply {
            text = item.type; textSize = 14f; typeface = Typeface.DEFAULT_BOLD
            setTextColor(Color.rgb(28, 45, 83))
        })
        if (item.description.isNotBlank()) details.addView(TextView(this).apply {
            text = item.description; textSize = 11f; setTextColor(Color.rgb(105, 117, 145))
            setPadding(0, 3, 0, 0)
        })
        details.addView(TextView(this).apply {
            text = item.date; textSize = 10f; setTextColor(Color.rgb(145, 153, 174))
            setPadding(0, 4, 0, 0)
        })
        row.addView(details, LinearLayout.LayoutParams(0, -2, 1f))
        row.addView(TextView(this).apply {
            text = (if (outgoing) "−" else if (incoming) "+" else "") + String.format("%.2f ₺", item.amount)
            textSize = 14f; typeface = Typeface.DEFAULT_BOLD; setTextColor(accent)
            gravity = Gravity.CENTER_VERTICAL
        })
        root.addView(row, LinearLayout.LayoutParams(-1, -2).apply { topMargin = 5; bottomMargin = 5 })
    }


    private fun startQrScan() {
        if (idToken.isNullOrBlank()) {
            toast("Önce hesabına giriş yap.")
            return
        }

        try {
            val scanner = com.google.mlkit.vision.codescanner.GmsBarcodeScanning.getClient(this)
            scanner.startScan()
                .addOnSuccessListener { barcode ->
                    val raw = (barcode.rawValue ?: "").trim()
                    // QR içinde yalnızca Firebase işlem kimliği bulunur.
                    // Firestore ID'leri bu projede 40 karakterlik hex dizisidir.
                    if (!raw.matches(Regex("^[a-fA-F0-9]{40}$"))) {
                        toast("Geçersiz QR kodu. İşlem kimliği okunamadı.")
                    } else {
                        confirmQrPayment(raw)
                    }
                }
                .addOnCanceledListener {
                    toast("QR tarama iptal edildi.")
                }
                .addOnFailureListener { error ->
                    toast("QR okuyucu açılamadı: ${error.localizedMessage ?: "bilinmeyen hata"}")
                }
        } catch (e: Exception) {
            toast("QR okuyucu açılamadı: ${e.localizedMessage ?: "bilinmeyen hata"}")
        }
    }

    private fun confirmQrPayment(islemId: String) {
        thread {
            try {
                val token = idToken ?: error("Oturum bulunamadı.")
                val info = request(apiBase + "/qr_odemeler/" + URLEncoder.encode(islemId, "UTF-8"),
                    "GET", null, token)
                val fields = info.optJSONObject("fields") ?: error("QR belgesi okunamadı.")
                val status = stringValue(fields, "durum")
                val expiryText = fields.optJSONObject("sonKullanma")?.optString("timestampValue") ?: ""
                val expiry = try { Instant.parse(expiryText).toEpochMilli() } catch (_: Exception) { 0L }
                val amount = numberValue(fields, "tutar")
                val cashier = stringValue(fields, "kasaAdi").ifBlank { "Kasa" }
                val cashierId = stringValue(fields, "kasaId")
                if (status != "bekliyor") error("Bu QR isteği artık geçerli değil.")
                if (expiry <= System.currentTimeMillis()) {
                    patchFields(info.getString("name"), JSONObject().put("durum", strField("suresi_doldu")), listOf("durum"), token)
                    error("QR kodunun süresi dolmuş.")
                }
                if (!amount.isFinite() || amount <= 0.0 || cashierId.isBlank()) error("QR ödeme bilgileri geçersiz.")
                // Okutulma bilgisi aynı belgeye yazılır; kasa uygulaması bunu anında/polling ile görür.
                // QR'ı okutan hesabın UID'sini de kaydet. Firestore kuralları
                // yalnızca kendi UID'sini belgeye yazan kullanıcıya güncelleme izni verir.
                patchFields(info.getString("name"),
                    JSONObject().put("durum", strField("onay_bekliyor"))
                        .put("uid", strField(firebaseUid ?: "")),
                    listOf("durum", "uid"), token)
                runOnUiThread {
                    android.app.AlertDialog.Builder(this)
                        .setTitle("QR ile ödeme")
                        .setMessage(cashier + "\nTutar: " + String.format("%.2f ₺", amount))
                        .setNegativeButton("Reddet") { _, _ ->
                            thread {
                                try {
                                    val currentToken = idToken ?: error("Oturum kapatılmış.")
                                    val latest = request(apiBase + "/qr_odemeler/" + URLEncoder.encode(islemId, "UTF-8"), "GET", null, currentToken)
                                    val latestFields = latest.optJSONObject("fields") ?: error("QR belgesi okunamadı.")
                                    if (stringValue(latestFields, "durum") == "onay_bekliyor") {
                                        patchFields(latest.getString("name"),
                                            JSONObject().put("durum", strField("reddedildi")).put("uid", strField(firebaseUid ?: "")),
                                            listOf("durum", "uid"), currentToken)
                                    }
                                    runOnUiThread { toast("Ödeme reddedildi.") }
                                } catch (e: Exception) {
                                    runOnUiThread { toast("İşlem yanıtlanamadı: " + (e.message ?: "Bilinmeyen hata")) }
                                }
                            }
                        }
                        .setPositiveButton("Ödemeyi onayla") { _, _ ->
                            thread {
                                try {
                                    completeQrPayment(islemId)
                                    runOnUiThread { toast("QR ödeme başarıyla tamamlandı."); loadWallet() }
                                } catch (e: Exception) {
                                    runOnUiThread { toast("Ödeme başarısız: " + (e.message ?: "Bilinmeyen hata")) }
                                }
                            }
                        }
                        .show()
                }
            } catch (e: Exception) {
                runOnUiThread { toast("QR okunamadı: " + (e.message ?: "Bilinmeyen hata")) }
            }
        }
    }

    private fun completeQrPayment(islemId: String) {
        val token = idToken ?: error("Oturum bulunamadı.")
        try {
            val response = request(
                "https://mobilcuzdan-api.onrender.com/qrOdemeOnayla",
                "POST",
                JSONObject().put("islemId", islemId).toString(),
                token
            )
            if (!response.optBoolean("success", false)) {
                error(response.optString("message", "QR ödeme sunucuda tamamlanamadı."))
            }
        } catch (e: Exception) {
            val hata = e.message ?: ""
            if (hata.contains("HTTP 409") || hata.contains("INSUFFICIENT_BALANCE")) {
                val qr = request(
                    apiBase + "/qr_odemeler/" + URLEncoder.encode(islemId, "UTF-8"),
                    "GET", null, token
                )
                val belgeAdi = qr.optString("name")
                if (belgeAdi.isBlank()) error("QR belgesi bulunamadı; kasa bilgilendirilemedi.")
                patchFields(
                    belgeAdi,
                    JSONObject().put("durum", strField("yetersiz_bakiye")),
                    listOf("durum"),
                    token
                )
                error("Yetersiz bakiye.")
            }
            throw e
        }
    }

    private fun showHistoryScreen() {
        baseScreen("İşlem geçmişi")
        note("Cüzdanındaki son hareketler",13f)
        val status=TextView(this).apply { text="İşlemler yükleniyor..."; textSize=13f; setTextColor(Color.rgb(75,110,115)); setPadding(3,10,3,10) }
        root.addView(status)
        thread {
            try {
                val token=idToken ?: error("Oturum bulunamadı")
                val items=loadHistory(token,cardUid ?: error("Kart bulunamadı"))
                runOnUiThread {
                    status.text=if(items.isEmpty()) "Henüz işlem yapılmamış." else "Son "+items.size+" işlem"
                    items.forEach { item -> addTransactionCard(item, false) }
                    button("←    Ana sayfaya dön") { loadWallet() }
                    bottomNav()
                }
            } catch(e:Exception) {
                runOnUiThread { status.text="Geçmiş yüklenemedi: "+e.message; button("Tekrar dene") { showHistoryScreen() }; button("←    Ana sayfaya dön") { loadWallet() } }
            }
        }
    }

    private fun showProfile() {
        baseScreen("Profilim")
        cardBox("HESAP ÖZETİ",true)
        section("E-POSTA"); cardBox(accountEmail ?: "-")
        section("KART KİMLİĞİ"); cardBox(cardUid ?: "-")
        section("GÜNCEL BAKİYE"); cardBox(String.format("%.2f ₺", currentBalance))
        section("HESAP TÜRÜ"); cardBox(when { isAdmin -> "Yönetici"; isCashier -> "Kasa"; else -> "Standart kullanıcı" })
        note("Firebase kullanıcı kimliği: " + (firebaseUid ?: "-"), 10f)
        note("Hesap bilgileri Firebase'den alınır.")
        button("←    Cüzdana dön") { loadWallet() }
        button("⇥    Çıkış yap") { logout() }
    }
    private fun logout() {
        clearSession()
        idToken = null
        firebaseUid = null
        accountEmail = null
        cardUid = null
        cardDocument = null
        currentBalance = 0.0
        isAdmin = false
        isCashier = false
        showLogin()
    }

    private fun showTransferDialog() {
        val recipient = field("Alıcının kart UID'si")
        val amount = field("Tutar (TL)", numeric = true)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(32, 8, 32, 0)
            addView(recipient)
            addView(amount)
        }
        AlertDialogBuilder("Para gönder", "Alıcının kart UID'sini gir.", layout) {
            val value = amount.text.toString().replace(',', '.').toDoubleOrNull()
            val target = recipient.text.toString().trim()
            if (target.isBlank() || value == null || value <= 0) {
                toast("Alıcı ve geçerli tutar gerekli.")
            } else {
                transfer(target, value)
            }
        }
    }

    private fun transfer(targetUid: String, amount: Double) {
        runTask({
            val token = idToken ?: error("Oturum bulunamadı")
            if (targetUid == cardUid) error("Kendine para gönderemezsin.")
            if (amount > currentBalance) error("Yetersiz bakiye.")
            val targetDoc = queryDocs(query("kartlar", "uid", targetUid, 1), token).firstOrNull()
                ?: error("Alıcı kartı bulunamadı.")
            val targetBalance = numberValue(targetDoc.optJSONObject("fields") ?: JSONObject(), "bakiye")
            val ownName = cardDocument ?: error("Kart belgesi bulunamadı.")
            val targetName = targetDoc.optString("name")
            val ownNext = currentBalance - amount
            val targetNext = targetBalance + amount
            val timestamp = Instant.now().toString()
            val writes = JSONArray()
            writes.put(updateWrite(ownName, JSONObject().put("bakiye", numField(ownNext)), listOf("bakiye")))
            writes.put(updateWrite(targetName, JSONObject().put("bakiye", numField(targetNext)), listOf("bakiye")))
            writes.put(updateWrite(newDocumentName("islemler"), transactionFields(cardUid!!, "Giden transfer", amount, "Alıcı: " + targetUid, ownNext, timestamp)))
            writes.put(updateWrite(newDocumentName("islemler"), transactionFields(targetUid, "Gelen transfer", amount, "Gönderen: " + cardUid, targetNext, timestamp)))
            commitWrites(writes, token)
        }) { error ->
            if (error == null) {
                toast("Transfer tamamlandı.")
                loadWallet()
            } else toast("Transfer başarısız: " + error.message)
        }
    }

    private fun showRequestMoneyDialog() {
        val target = field("İstenen kişinin kart UID'si")
        val amount = field("İstenecek tutar (TL)", numeric = true)
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(32, 8, 32, 0)
            addView(target)
            addView(amount)
        }
        AlertDialogBuilder("Para iste", "Belirttiğin kullanıcıya bir ödeme talebi gönderilir. Kabul etmeden bakiyesi değişmez.", layout) {
            val uid = target.text.toString().trim()
            val value = amount.text.toString().replace(',', '.').toDoubleOrNull()
            if (uid.isBlank()) { toast("Kart UID'si gerekli."); return@AlertDialogBuilder }
            if (uid == cardUid) { toast("Kendinden para isteyemezsin."); return@AlertDialogBuilder }
            if (value == null || !value.isFinite() || value <= 0.0) { toast("Geçerli bir tutar gir."); return@AlertDialogBuilder }
            runTask({
                val token = idToken ?: error("Oturum bulunamadı.")
                val ownCards = queryDocs(query("kartlar", "uid", cardUid ?: error("Kart bulunamadı."), 2), token)
                val ownCard = ownCards.firstOrNull {
                    stringValue(it.optJSONObject("fields") ?: JSONObject(), "authUid") == (firebaseUid ?: "")
                } ?: error("Hesabına bağlı kart bulunamadı.")
                val recipients = queryDocs(query("kartlar", "uid", uid, 2), token)
                if (recipients.isEmpty()) error("Alıcı cüzdanı bulunamadı.")
                val recipientFields = recipients.first().optJSONObject("fields") ?: JSONObject()
                if (recipientFields.optJSONObject("aktif")?.optBoolean("booleanValue", true) == false) error("Alıcı cüzdanı pasif.")
                val requestFields = JSONObject()
                    .put("gonderenUid", strField(cardUid ?: ""))
                    .put("aliciUid", strField(uid))
                    .put("tutar", numField(value))
                    .put("durum", strField("bekliyor"))
                    .put("olusturulma", timeField())
                createDocument("para_istekleri", requestFields)
            }) { error ->
                if (error == null) toast("Para isteği gönderildi.")
                else showProblem("Para isteği gönderilemedi", error.message ?: "Bilinmeyen sunucu hatası.")
            }
        }
    }

    private fun showMoneyRequests() {
        baseScreen("Para istekleri")
        note("Gelen talepleri kabul edebilir veya reddedebilirsin.")
        val status = TextView(this).apply {
            text = "İstekler yükleniyor..."
            textSize = 13f
            setTextColor(Color.rgb(70,100,110))
            setPadding(4,12,4,12)
        }
        root.addView(status)
        thread {
            try {
                val token = idToken ?: error("Oturum bulunamadı.")
                val ownUid = cardUid ?: error("Kart bulunamadı.")
                val incomingDocs = queryDocs(query("para_istekleri", "aliciUid", ownUid, 50), token)
                val outgoingDocs = queryDocs(query("para_istekleri", "gonderenUid", ownUid, 50), token)
                val incoming = JSONArray()
                val outgoing = JSONArray()
                fun pack(doc: JSONObject): JSONObject {
                    val f = doc.optJSONObject("fields") ?: JSONObject()
                    return JSONObject()
                        .put("id", doc.optString("name").substringAfterLast("/"))
                        .put("tutar", numberValue(f, "tutar"))
                        .put("durum", stringValue(f, "durum"))
                        .put("gonderenUid", stringValue(f, "gonderenUid"))
                        .put("aliciUid", stringValue(f, "aliciUid"))
                }
                incomingDocs.forEach { incoming.put(pack(it)) }
                outgoingDocs.forEach { outgoing.put(pack(it)) }
                runOnUiThread {
                    root.removeView(status)
                    section("GELEN İSTEKLER")
                    if (incoming.length() == 0) note("Bekleyen gelen para isteği yok.")
                    for (i in 0 until incoming.length()) {
                        val item = incoming.getJSONObject(i)
                        val requestId = item.optString("id")
                        val sender = item.optString("gonderenUid")
                        val amount = item.optDouble("tutar")
                        val state = item.optString("durum")
                        if (state == "bekliyor") {
                            cardBox("Gönderen: $sender\nTutar: " + String.format("%.2f ₺", amount))
                            button("✓  Kabul et") { answerMoneyRequest(requestId, true) }
                            button("✕  Reddet") { answerMoneyRequest(requestId, false) }
                        } else {
                            note("Gönderen: $sender • " + String.format("%.2f ₺", amount) + " • " + state)
                        }
                    }
                    section("GÖNDERDİĞİM İSTEKLER")
                    if (outgoing.length() == 0) note("Henüz para isteği göndermedin.")
                    for (i in 0 until outgoing.length()) {
                        val item = outgoing.getJSONObject(i)
                        note("Alıcı: " + item.optString("aliciUid") + " • " +
                            String.format("%.2f ₺", item.optDouble("tutar")) + " • " + item.optString("durum"))
                    }
                    button("↻  Yenile") { showMoneyRequests() }
                    button("←  Cüzdana dön") { loadWallet() }
                }
            } catch (e: Exception) {
                runOnUiThread {
                    status.text = "İstekler yüklenemedi: " + (e.message ?: "Bilinmeyen hata")
                    button("Tekrar dene") { showMoneyRequests() }
                    button("←  Cüzdana dön") { loadWallet() }
                }
            }
        }
    }

    private fun answerMoneyRequest(requestId: String, accept: Boolean) {
        runTask({
            val token = idToken ?: error("Oturum bulunamadı.")
            val ownUid = cardUid ?: error("Kart bulunamadı.")
            val ownCardName = cardDocument ?: error("Kart belgesi bulunamadı.")
            val requestUrl = apiBase + "/para_istekleri/" + URLEncoder.encode(requestId, "UTF-8")
            val initial = request(requestUrl, "GET", null, token)
            val initialFields = initial.optJSONObject("fields") ?: error("Para isteği bulunamadı.")
            val senderUid = stringValue(initialFields, "gonderenUid")
            if (stringValue(initialFields, "aliciUid") != ownUid) error("Bu isteği yanıtlama yetkin yok.")
            if (stringValue(initialFields, "durum") != "bekliyor") error("Bu istek daha önce yanıtlanmış.")
            val senderDocs = queryDocs(query("kartlar", "uid", senderUid, 2), token)
            val senderCard = senderDocs.firstOrNull() ?: error("İsteği gönderenin cüzdanı bulunamadı.")
            val senderCardName = senderCard.optString("name")
            if (senderCardName.isBlank()) error("Gönderen kart belgesi okunamadı.")

            val txStart = request(apiBase + ":beginTransaction", "POST",
                JSONObject().put("options", JSONObject().put("readWrite", JSONObject())).toString(), token)
            val transactionId = txStart.getString("transaction")
            val txQuery = "?transaction=" + URLEncoder.encode(transactionId, "UTF-8")
            try {
                val freshRequest = request(requestUrl + txQuery, "GET", null, token)
                val freshFields = freshRequest.optJSONObject("fields") ?: error("Para isteği bulunamadı.")
                if (stringValue(freshFields, "durum") != "bekliyor") error("Bu istek daha önce yanıtlanmış.")
                if (stringValue(freshFields, "aliciUid") != ownUid) error("Bu isteği yanıtlama yetkin yok.")
                val writes = JSONArray()
                val state = if (accept) "onaylandi" else "reddedildi"
                if (accept) {
                    val senderFresh = request("https://firestore.googleapis.com/v1/" + senderCardName + txQuery, "GET", null, token)
                    val payerFresh = request("https://firestore.googleapis.com/v1/" + ownCardName + txQuery, "GET", null, token)
                    val senderFields = senderFresh.optJSONObject("fields") ?: error("Gönderen kartı okunamadı.")
                    val payerFields = payerFresh.optJSONObject("fields") ?: error("Ödeyen kartı okunamadı.")
                    val amount = numberValue(freshFields, "tutar")
                    val senderBalance = numberValue(senderFields, "bakiye")
                    val payerBalance = numberValue(payerFields, "bakiye")
                    if (!amount.isFinite() || amount <= 0.0) error("İstek tutarı geçersiz.")
                    if (payerBalance + 0.000001 < amount) error("Gönderen kullanıcının bakiyesi yetersiz.")
                    val senderNext = kotlin.math.round((senderBalance + amount) * 100.0) / 100.0
                    val payerNext = kotlin.math.round((payerBalance - amount) * 100.0) / 100.0
                    writes.put(updateWrite(senderCardName, JSONObject().put("bakiye", numField(senderNext)), listOf("bakiye")))
                    writes.put(updateWrite(ownCardName, JSONObject().put("bakiye", numField(payerNext)), listOf("bakiye")))
                    val now = Instant.now()
                    val date = now.toString().substring(0, 10)
                    val time = now.toString().substring(11, 19)
                    fun transactionWrite(uid: String, type: String, balance: Double, description: String): JSONObject {
                        val id = "pr_" + System.currentTimeMillis().toString() + "_" + (0..999999).random()
                        val name = "projects/" + BuildConfig.FIREBASE_PROJECT_ID +
                            "/databases/(default)/documents/islemler/" + id
                        val fields = JSONObject()
                            .put("uid", strField(uid))
                            .put("islem", strField(type))
                            .put("miktar", numField(amount))
                            .put("bakiye", numField(balance))
                            .put("aciklama", strField(description))
                            .put("tarih", strField(date))
                            .put("saat", strField(time))
                        return JSONObject()
                            .put("update", JSONObject().put("name", name).put("fields", fields))
                            .put("currentDocument", JSONObject().put("exists", false))
                    }
                    writes.put(transactionWrite(senderUid, "Gelen para isteği ödemesi", senderNext, "Ödeyen: " + ownUid))
                    writes.put(transactionWrite(ownUid, "Giden para isteği ödemesi", payerNext, "Para isteği: " + senderUid))
                }
                val answerFields = JSONObject()
                    .put("durum", strField(state))
                    .put("yanitZamani", timeField())
                writes.put(updateWrite(freshRequest.getString("name"), answerFields, listOf("durum", "yanitZamani")))
                request(apiBase + ":commit", "POST",
                    JSONObject().put("writes", writes).put("transaction", transactionId).toString(), token)
            } catch (e: Exception) {
                try {
                    request(apiBase + ":rollback", "POST",
                        JSONObject().put("transaction", transactionId).toString(), token)
                } catch (_: Exception) {}
                throw e
            }
        }) { error ->
            if (error == null) {
                toast(if (accept) "Para isteği kabul edildi." else "Para isteği reddedildi.")
                loadWallet()
            } else {
                showProblem("İstek yanıtlanamadı", error.message ?: "Bilinmeyen hata.")
                showMoneyRequests()
            }
        }
    }

    private fun showDonationDialog() {
        val amount = field("Bağış tutarı (TL)", numeric = true)
        val cause = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                listOf("Eğitim", "Hayvanları koruma", "Çevre", "İhtiyaç sahipleri"))
        }
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(32, 8, 32, 0)
            addView(amount)
            addView(cause)
        }
        AlertDialogBuilder("Bağış yap", "Bağış işlemi olarak kaydedilir.", layout) {
            val value = amount.text.toString().replace(',', '.').toDoubleOrNull()
            if (value == null || value <= 0) toast("Geçerli bir tutar gir.")
            else donate(value, cause.selectedItem.toString())
        }
    }

    private fun donate(amount: Double, cause: String) {
        runTask({
            val token = idToken ?: error("Oturum bulunamadı")
            if (amount > currentBalance) error("Yetersiz bakiye.")
            val next = currentBalance - amount
            val timestamp = Instant.now().toString()
            val writes = JSONArray()
            writes.put(updateWrite(cardDocument ?: error("Kart belgesi bulunamadı."), JSONObject().put("bakiye", numField(next)), listOf("bakiye")))
            writes.put(updateWrite(newDocumentName("islemler"), transactionFields(cardUid!!, "Bağış", amount, cause, next, timestamp)))
            writes.put(updateWrite(newDocumentName("bagislar"), JSONObject()
                .put("uid", strField(cardUid!!))
                .put("kategori", strField(cause))
                .put("miktar", numField(amount))
                .put("tarih", JSONObject().put("timestampValue", timestamp))))
            commitWrites(writes, token)
        }) { error ->
            if (error == null) {
                toast("Bağış kaydı oluşturuldu.")
                loadWallet()
            } else toast("Bağış yapılamadı: " + error.message)
        }
    }

    private fun showAdminPanel() {
        baseScreen("Yönetim")
        cardBox("Yönetici paneli",true)
        val status = TextView(this).apply { text="Sistem istatistikleri yükleniyor..."; textSize=12f; setTextColor(Color.WHITE); setPadding(3,10,3,10) }
        root.addView(status)
        thread {
            try {
                val token=idToken ?: error("Oturum yok")
                val cards=queryDocs(query("kartlar",null,null,500),token)
                val tx=queryDocs(query("islemler",null,null,500),token)
                val total=cards.sumOf { numberValue(it.optJSONObject("fields") ?: JSONObject(),"bakiye") }
                val donations=tx.filter { stringValue(it.optJSONObject("fields") ?: JSONObject(),"islem").contains("Bağış",true) }
                    .sumOf { numberValue(it.optJSONObject("fields") ?: JSONObject(),"miktar") }
                runOnUiThread {
                    status.text="Güncel sistem özeti"
                    section("SİSTEM İSTATİSTİKLERİ")
                    cardBox("Kayıtlı kart\n"+cards.size)
                    cardBox("Toplam cüzdan bakiyesi\n"+String.format("%.2f ₺",total))
                    cardBox("Kaydedilen işlem\n"+tx.size)
                    cardBox("Bağış toplamı\n"+String.format("%.2f ₺",donations))
                    section("YÖNETİM ARAÇLARI")
                    button("♙    Kullanıcıları yönet") { showUsers() }
                    button("✉    Yöneticilik başvuruları") { showAdminRequests() }
                    button("↻    Yenile") { showAdminPanel() }
                    button("←    Cüzdana dön") { loadWallet() }
                }
            } catch(e:Exception) {
                runOnUiThread {
                    status.text="İstatistikler yüklenemedi: "+e.message
                    button("Tekrar dene") { showAdminPanel() }
                    button("←    Cüzdana dön") { loadWallet() }
                }
            }
        }
    }
    private fun showAdminRequests() {
        if (!isAdmin) {
            showProblem("Yetki yok", "Bu ekran yalnızca baş yöneticiye açıktır.")
            return
        }
        baseScreen("Yöneticilik başvuruları")
        note("Kullanıcıların gönderdiği başvuruları buradan onaylayabilir veya reddedebilirsin.")
        val status = TextView(this).apply {
            text = "Başvurular yükleniyor..."
            textSize = 13f
            setTextColor(Color.WHITE)
            setPadding(4, 12, 4, 12)
        }
        root.addView(status)
        thread {
            try {
                val token = idToken ?: error("Oturum bulunamadı.")
                val docs = queryDocs(query("yonetici_istekleri", null, null, 500), token)
                val applications = docs.mapNotNull { doc ->
                    val fields = doc.optJSONObject("fields") ?: JSONObject()
                    val email = stringValue(fields, "email").trim().lowercase()
                    val state = stringValue(fields, "durum")
                    if (email.isBlank()) null else Triple(doc, email, state)
                }.sortedByDescending { it.third == "bekliyor" }
                runOnUiThread {
                    root.removeView(status)
                    section("BEKLEYEN BAŞVURULAR")
                    val pending = applications.filter { it.third == "bekliyor" }
                    if (pending.isEmpty()) note("Bekleyen yöneticilik başvurusu yok.")
                    pending.forEach { item ->
                        val doc = item.first
                        val email = item.second
                        cardBox("E-posta: " + email)
                        button("✓  Onayla") { answerAdminRequest(doc, email, true) }
                        button("✕  Reddet") { answerAdminRequest(doc, email, false) }
                    }
                    section("GEÇMİŞ BAŞVURULAR")
                    val history = applications.filter { it.third != "bekliyor" }
                    if (history.isEmpty()) note("Henüz sonuçlandırılmış başvuru yok.")
                    history.forEach { item -> note(item.second + "  •  " + item.third) }
                    button("↻  Yenile") { showAdminRequests() }
                    button("←  Yönetim paneline dön") { showAdminPanel() }
                }
            } catch (e: Exception) {
                runOnUiThread {
                    status.text = "Başvurular alınamadı: " + (e.message ?: "Bilinmeyen hata")
                    button("Tekrar dene") { showAdminRequests() }
                    button("←  Yönetim paneline dön") { showAdminPanel() }
                }
            }
        }
    }

    private fun answerAdminRequest(doc: JSONObject, email: String, approve: Boolean) {
        runTask({
            val token = idToken ?: error("Oturum bulunamadı.")
            val normalizedEmail = email.trim().lowercase()
            if (normalizedEmail == "ceylanahmetseyit@gmail.com") error("Baş yönetici hesabı değiştirilemez.")
            if (approve) {
                val targetUid = stringValue(doc.optJSONObject("fields") ?: JSONObject(), "uid")
                if (targetUid.isBlank()) error("Başvuranın Firebase UID bilgisi bulunamadı.")
                val encodedUid = URLEncoder.encode(targetUid, "UTF-8")
                val roleUrl = apiBase + "/kasa_yetkileri/" + encodedUid
                val existingRole = try {
                    request(roleUrl, "GET", null, token)
                } catch (e: Exception) {
                    if (e.message?.contains("404") == true || e.message?.contains("NOT_FOUND") == true) null else throw e
                }
                val roleFields = JSONObject()
                    .put("uid", strField(targetUid))
                    .put("email", strField(normalizedEmail))
                    .put("rol", strField("yonetici"))
                if (existingRole == null) {
                    request(apiBase + "/kasa_yetkileri?documentId=" + encodedUid, "POST", JSONObject().put("fields", roleFields).toString(), token)
                } else {
                    patchFields(existingRole.optString("name"), roleFields, listOf("uid", "email", "rol"), token)
                }
            }
            val state = if (approve) "onaylandi" else "reddedildi"
            patchFields(doc.optString("name"), JSONObject().put("durum", strField(state)), listOf("durum"), token)
        }) { failure ->
            if (failure == null) {
                toast(if (approve) "Başvuru onaylandı; yönetici yetkisi verildi." else "Başvuru reddedildi.")
                showAdminRequests()
            } else {
                showProblem("Başvuru işlenemedi", failure.message ?: "Bilinmeyen hata.")
            }
        }
    }

    private fun showUsers() {
        baseScreen("Kullanıcılar")
        note("Kart UID'si veya e-posta ile ara. Bir kullanıcıya dokunarak bakiyesini düzenleyebilirsin.")
        val search = field("Kart UID veya e-posta ara")
        root.addView(search, LinearLayout.LayoutParams(-1,112).apply { topMargin=5; bottomMargin=8 })
        val status=TextView(this).apply { text="Kullanıcılar yükleniyor..."; textSize=13f; setTextColor(Color.WHITE); setPadding(3,10,3,10) }
        root.addView(status)
        val list = LinearLayout(this).apply { orientation=LinearLayout.VERTICAL }
        root.addView(list, LinearLayout.LayoutParams(-1,-2))
        button("←    Yönetici paneline dön") { showAdminPanel() }
        thread {
            try {
                val docs=queryDocs(query("kartlar",null,null,500),idToken ?: error("Oturum yok"))
                runOnUiThread {
                    val render = {
                        val term=search.text.toString().trim().lowercase()
                        val filtered=docs.filter { doc ->
                            val f=doc.optJSONObject("fields") ?: JSONObject()
                            stringValue(f,"uid").lowercase().contains(term) ||
                                stringValue(f,"email").lowercase().contains(term)
                        }
                        status.text=filtered.size.toString()+" / "+docs.size+" kullanıcı gösteriliyor"
                        list.removeAllViews()
                        filtered.forEach { doc ->
                            val f=doc.optJSONObject("fields") ?: JSONObject()
                            val uid=stringValue(f,"uid")
                            val email=stringValue(f,"email").ifBlank { "E-posta kayıtlı değil" }
                            val balance=numberValue(f,"bakiye")
                            val row=LinearLayout(this).apply {
                                orientation=LinearLayout.VERTICAL
                                setPadding(16,13,16,13)
                                background=panel(Color.WHITE,17f)
                                elevation=2f
                            }
                            row.addView(TextView(this).apply {
                                text=uid; textSize=15f; typeface=Typeface.DEFAULT_BOLD
                                setTextColor(Color.rgb(28,45,83))
                            })
                            row.addView(TextView(this).apply {
                                text=email; textSize=11f; setTextColor(Color.rgb(110,122,150))
                                setPadding(0,3,0,4)
                            })
                            row.addView(TextView(this).apply {
                                text=String.format("%.2f ₺",balance)
                                textSize=13f; typeface=Typeface.DEFAULT_BOLD
                                setTextColor(Color.rgb(35,105,195))
                            })
                            list.addView(row,LinearLayout.LayoutParams(-1,-2).apply { topMargin=4; bottomMargin=4 })
                        }
                    }
                    render()
                    search.addTextChangedListener(object : android.text.TextWatcher {
                        override fun beforeTextChanged(s: CharSequence?, start: Int, count: Int, after: Int) {}
                        override fun onTextChanged(s: CharSequence?, start: Int, before: Int, count: Int) { render() }
                        override fun afterTextChanged(s: android.text.Editable?) {}
                    })
                }
            } catch(e:Exception) { runOnUiThread { status.text="Kullanıcılar yüklenemedi: "+e.message } }
        }
    }
    private data class TransactionItem(
        val type: String,
        val amount: Double,
        val description: String,
        val date: String,
        val sortTime: Long
    )

    private fun loadHistory(token: String, uid: String): List<TransactionItem> {
        // Yeni QR kayıtları kart UID'siyle, eski sürüm kayıtları Firebase Auth UID'siyle yazılmıştı.
        // İkisini de okuyup aynı belgeyi iki kez göstermiyoruz.
        val byCardUid = queryDocs(query("islemler", "uid", uid, 100), token)
        val auth = firebaseUid.orEmpty()
        val byLegacyAuthUid = if (auth.isNotBlank() && auth != uid) {
            queryDocs(query("islemler", "uid", auth, 100), token)
        } else emptyList()
        val docs = (byCardUid + byLegacyAuthUid).distinctBy { it.optString("name") }
        return docs.map { doc ->
            val f = doc.optJSONObject("fields") ?: JSONObject()
            val type = stringValue(f, "islem").ifBlank { "İşlem" }
            val amount = numberValue(f, "miktar")
            val description = stringValue(f, "aciklama")
            val timestampField = f.optJSONObject("tarih")?.optString("timestampValue").orEmpty()
            val rawDate = if (timestampField.isNotBlank()) timestampField else stringValue(f, "tarih")
            val rawTime = stringValue(f, "saat").ifBlank { "00:00:00" }
            val sortTime = try {
                if (timestampField.isNotBlank()) {
                    Instant.parse(timestampField).toEpochMilli()
                } else {
                    java.time.LocalDateTime.parse(rawDate + "T" + rawTime)
                        .toInstant(java.time.ZoneOffset.UTC).toEpochMilli()
                }
            } catch (_: Exception) {
                0L
            }
            val date = if (timestampField.isNotBlank()) {
                timestampField.replace("T", " ").substringBefore(".").removeSuffix("Z")
            } else if (rawDate.isBlank()) "" else rawDate + " " + rawTime
            TransactionItem(type, amount, description, date, sortTime)
        }.sortedByDescending { it.sortTime }
    }

    private fun query(collection: String, field: String?, value: String?, limit: Int): JSONObject {
        val structured = JSONObject().put("from", JSONArray().put(JSONObject().put("collectionId", collection)))
        if (field != null && value != null) {
            structured.put("where", JSONObject().put("fieldFilter", JSONObject()
                .put("field", JSONObject().put("fieldPath", field))
                .put("op", "EQUAL")
                .put("value", strField(value))))
        }
        structured.put("limit", limit)
        return JSONObject().put("structuredQuery", structured)
    }

    private fun queryDocs(query: JSONObject, token: String): List<JSONObject> {
        val arr = request(apiBase + ":runQuery", "POST", query.toString(), token).getJSONArray("array")
        val result = mutableListOf<JSONObject>()
        for (i in 0 until arr.length()) {
            val doc = arr.optJSONObject(i)?.optJSONObject("document")
            if (doc != null) result.add(doc)
        }
        return result
    }

    private fun newDocumentName(collection: String): String {
        val id = "islem_" + System.currentTimeMillis().toString() + "_" + (0..999999).random()
        return apiBase + "/" + collection + "/" + id
    }

    private fun transactionFields(uid: String, type: String, amount: Double, description: String, balance: Double, timestamp: String): JSONObject {
        return JSONObject()
            .put("uid", strField(uid))
            .put("islem", strField(type))
            .put("miktar", numField(amount))
            .put("aciklama", strField(description))
            .put("bakiye", numField(balance))
            .put("tarih", JSONObject().put("timestampValue", timestamp))
    }

    private fun updateWrite(name: String, fields: JSONObject, masks: List<String> = emptyList()): JSONObject {
        val write = JSONObject().put("update", JSONObject().put("name", name).put("fields", fields))
        if (masks.isNotEmpty()) write.put("updateMask", JSONObject().put("fieldPaths", JSONArray(masks)))
        return write
    }

    private fun commitWrites(writes: JSONArray, token: String) {
        request(apiBase + ":commit", "POST", JSONObject().put("writes", writes).toString(), token)
    }

    private fun createDocument(collection: String, fields: JSONObject) {
        val id = "islem_" + System.currentTimeMillis().toString() + "_" + (0..9999).random()
        request(apiBase + "/" + collection + "?documentId=" + id, "POST",
            JSONObject().put("fields", fields).toString(), idToken)
    }

    private fun updateBalance(documentName: String, balance: Double, token: String) {
        patchFields(documentName, JSONObject().put("bakiye", numField(balance)), listOf("bakiye"), token)
    }

    private fun patchFields(name: String, fields: JSONObject, masks: List<String>, token: String) {
        val mask = masks.joinToString("&") { "updateMask.fieldPaths=" + URLEncoder.encode(it, "UTF-8") }
        request("https://firestore.googleapis.com/v1/" + name + "?" + mask, "PATCH",
            JSONObject().put("fields", fields).toString(), token)
    }

    private fun addTransaction(uid: String, type: String, amount: Double, description: String, balance: Double, token: String) {
        val fields = JSONObject()
            .put("uid", strField(uid))
            .put("islem", strField(type))
            .put("miktar", numField(amount))
            .put("aciklama", strField(description))
            .put("bakiye", numField(balance))
            .put("tarih", timeField())
        createDocument("islemler", fields)
    }

    private fun strField(value: String) = JSONObject().put("stringValue", value)
    private fun numField(value: Double) = JSONObject().put("doubleValue", value)
    private fun timeField() = JSONObject().put("timestampValue", Instant.now().toString())

    private fun stringValue(fields: JSONObject, name: String): String {
        return fields.optJSONObject(name)?.optString("stringValue") ?: ""
    }

    private fun numberValue(fields: JSONObject, name: String): Double {
        val value = fields.optJSONObject(name) ?: return 0.0
        return value.optDouble("doubleValue", value.optString("integerValue", "0").toDoubleOrNull() ?: 0.0)
    }

    private fun AlertDialogBuilder(title: String, message: String, content: LinearLayout, confirm: () -> Unit) {
        val dialog = android.app.AlertDialog.Builder(this)
            .setTitle(title)
            .setMessage(message)
            .setView(content)
            .setNegativeButton("Vazgeç", null)
            .setPositiveButton("Devam", null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                confirm()
                dialog.dismiss()
            }
        }
        dialog.show()
    }

    private fun toast(message: String) {
        Toast.makeText(this, message, Toast.LENGTH_LONG).show()
    }

    private fun showProblem(title: String, message: String) {
        runOnUiThread {
            android.app.AlertDialog.Builder(this)
                .setTitle(title)
                .setMessage(message)
                .setPositiveButton("Tamam", null)
                .show()
        }
    }

    private fun request(url: String, method: String, body: String?, token: String? = null): JSONObject {
        val conn = URL(url).openConnection() as HttpURLConnection
        conn.requestMethod = method
        conn.connectTimeout = 15000
        conn.readTimeout = 15000
        conn.setRequestProperty("Content-Type", "application/json")
        if (token != null) conn.setRequestProperty("Authorization", "Bearer " + token)
        if (body != null) {
            conn.doOutput = true
            conn.outputStream.use { it.write(body.toByteArray(Charsets.UTF_8)) }
        }
        val code = conn.responseCode
        val stream = if (code in 200..299) conn.inputStream else conn.errorStream
        val text = stream?.bufferedReader()?.use { it.readText() } ?: ""
        conn.disconnect()
        if (code !in 200..299) {
            val message = try {
                val json = JSONObject(text)
                val nested = json.optJSONObject("error")
                when {
                    nested != null -> nested.optString("message", nested.toString())
                    json.has("error") -> json.optString("error")
                    json.has("message") -> json.optString("message")
                    else -> text
                }
            } catch (_: Exception) { text.ifBlank { "Sunucu yanıt vermedi." } }
            throw Exception("HTTP " + code + ": " + message)
        }
        return if (text.trim().startsWith("[")) JSONObject().put("array", JSONArray(text)) else if (text.isBlank()) JSONObject() else JSONObject(text)
    }
}
'''
target = Path("app/src/main/java/com/ahmo18/mobilcuzdan/MainActivity.kt")
target.parent.mkdir(parents=True, exist_ok=True)

# Blue canvas, white surfaces and a proper adaptive Android launcher icon.
source = source.replace('setBackgroundColor(Color.rgb(246,243,236))',
                        'background = ParticleGradientDrawable()')
source = source.replace('setColor(Color.rgb(31,43,48))', 'setColor(Color.WHITE)')
source = source.replace('setTextColor(Color.rgb(105,111,108))', 'setTextColor(Color.rgb(238,243,255))')
source = source.replace('setTextColor(Color.rgb(40,112,91))', 'setTextColor(Color.WHITE)')
source = source.replace('setTextColor(Color.rgb(39,52,53))', 'setTextColor(Color.rgb(25,39,75))')
source = source.replace('setHintTextColor(Color.rgb(142,148,139))', 'setHintTextColor(Color.rgb(115,128,158))')
source = source.replace('Color.rgb(218,218,205)', 'Color.rgb(220,228,248)')
source = source.replace('intArrayOf(Color.rgb(20,43,54), Color.rgb(24,91,91), Color.rgb(39,130,111))',
                        'intArrayOf(Color.rgb(28,76,220), Color.rgb(28,76,220), Color.rgb(28,76,220))')
source = source.replace('text = "₺"; textSize = 26f; typeface = Typeface.DEFAULT_BOLD',
                        'text = "₺"; textSize = 26f; typeface = Typeface.DEFAULT_BOLD')
source = source.replace('setTextColor(Color.WHITE); gravity = Gravity.CENTER\n            background = panel(Color.argb(45,255,255,255),16f)',
                        'setTextColor(Color.rgb(28,76,220)); gravity = Gravity.CENTER\n            background = panel(Color.rgb(235,241,255),16f)')
source = source.replace('setTextColor(Color.WHITE) })\n        brandText.addView', 'setTextColor(Color.rgb(28,55,120)) })\n        brandText.addView')
source = source.replace('setTextColor(Color.rgb(220,239,228))', 'setTextColor(Color.rgb(90,110,155))')
source = source.replace('setTextColor(if (large) Color.WHITE else Color.rgb(39,52,53))',
                        'setTextColor(Color.rgb(25,39,75))')
source = source.replace('background = if (large) android.graphics.drawable.GradientDrawable(\n                android.graphics.drawable.GradientDrawable.Orientation.TL_BR,\n                intArrayOf(Color.rgb(22,67,68),Color.rgb(38,119,91),Color.rgb(91,157,105))\n            ).apply { cornerRadius = 24f } else panel(Color.WHITE,19f)',
                        'background = panel(Color.WHITE,24f)')
source = source.replace('setTextColor(Color.rgb(255,255,255))\n            background = android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.LEFT_RIGHT, intArrayOf(Color.rgb(26,91,82),Color.rgb(54,137,99))).apply { cornerRadius = 17f }',
                        'setTextColor(Color.rgb(28,76,220))\n            background = panel(Color.WHITE,17f)')
target.write_text(source, encoding="utf-8")


import base64
res = Path("app/src/main/res")
icon_data = base64.b64decode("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")
for density in ("mdpi", "hdpi", "xhdpi", "xxhdpi", "xxxhdpi"):
    folder = res / ("mipmap-" + density)
    folder.mkdir(parents=True, exist_ok=True)
    (folder / "ic_launcher.jpg").write_bytes(icon_data)

# Eski vektör/adaptive ikonları kaldır: ikon, kitaplıktaki orijinal gradientli raster görsel.
for old in (
    res / "drawable" / "ic_launcher.xml",
    res / "drawable" / "ic_launcher_foreground.xml",
    res / "mipmap" / "ic_launcher.xml",
    res / "mipmap-anydpi-v26" / "ic_launcher.xml",
    res / "values" / "launcher_colors.xml",
):
    if old.exists():
        old.unlink()

manifest = Path("app/src/main/AndroidManifest.xml")
if manifest.exists():
    m = manifest.read_text(encoding="utf-8")
    import re
    m = re.sub(r'android:(?:roundIcon|icon)="[^"]+"', '', m)
    m = re.sub(r'(<application\b)', r'\1 android:icon="@mipmap/ic_launcher" android:roundIcon="@mipmap/ic_launcher"', m, count=1)
    # Google Code Scanner is provided by Google Play services; no custom Activity is needed.
    m = re.sub(r'\s*<activity[^>]*com\.journeyapps\.barcodescanner\.CaptureActivity[^>]*/>', '', m)
    m = re.sub(r'\s*<meta-data android:name="com\.google\.mlkit\.vision\.DEPENDENCIES"[^>]*/>', '', m)
    m = m.replace('</application>', '        <meta-data android:name="com.google.mlkit.vision.DEPENDENCIES" android:value="barcode" />\n    </application>', 1)

    # Google Code Scanner handles camera access inside Google Play services.
    m = re.sub(r'\s*<uses-permission android:name="android\.permission\.CAMERA"\s*/>', '', m)
    # ZXing library manifest already declares CaptureActivity; do not duplicate it.
    manifest.write_text(m, encoding="utf-8")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")

# Kotlin kaynak paketi, Manifest ve Gradle applicationId aynı olmalı.
g = re.sub(r'namespace\s*=\s*"[^"]+"', 'namespace = "com.ahmo18.mobilcuzdan"', g)
g = re.sub(r'applicationId\s*=\s*"[^"]+"', 'applicationId = "com.ahmo18.mobilcuzdan"', g)

# Uygulama Firebase REST API kullanır; google-services.json zorunluluğu yoktur.
g = re.sub(r'^\s*id\("com\.google\.gms\.google-services"\)\s*\n', '', g, flags=re.MULTILINE)
g = re.sub(r'^\s*id\("com\.google\.gms\.google-services"\)\s*$', '', g, flags=re.MULTILINE)
g = re.sub(r'^\s*implementation\("com\.google\.firebase:[^"]+"\)\s*\n', '', g, flags=re.MULTILINE)

# REST API için gerekli sabitler BuildConfig'e eklenir.
if "buildConfig = true" not in g:
    g = re.sub(r'buildFeatures\s*\{([^}]*)\}', lambda m: 'buildFeatures {' + m.group(1) + '\n        buildConfig = true\n    }', g, count=1)
    if "buildConfig = true" not in g:
        g = g.replace("android {", "android {\n    buildFeatures { buildConfig = true }", 1)
default_config = re.search(r'defaultConfig\s*\{', g)
if default_config:
    insert_at = default_config.end()
    fields = '''
        buildConfigField("String", "FIREBASE_PROJECT_ID", "\\"pos-sistemi-8c7be\\"")
        buildConfigField("String", "FIREBASE_API_KEY", "\\"AIzaSyBl-UGahl57jBcg56fvdRy-6IF2fkM9eU\\"")
'''
    if "FIREBASE_PROJECT_ID" not in g:
        g = g[:insert_at] + fields + g[insert_at:]
import re
g = re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 39', g)
g = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.8"', g)
gradle.write_text(g, encoding="utf-8")
if 'com.journeyapps:zxing-android-embedded' not in g:
    g = g.replace('dependencies {', 'dependencies {\n    implementation("com.journeyapps:zxing-android-embedded:4.3.0")', 1)
    gradle.write_text(g, encoding="utf-8")
if "com.google.android.gms:play-services-code-scanner" not in g:
    g = g.replace('dependencies {', 'dependencies {\n    implementation("com.google.android.gms:play-services-code-scanner:16.1.0")', 1)
    gradle.write_text(g, encoding="utf-8")
if "com.journeyapps:zxing-android-embedded" not in g:
    g += '\ndependencies { implementation("com.journeyapps:zxing-android-embedded:4.3.0") }\n'
    gradle.write_text(g, encoding="utf-8")
print("Mobil Cüzdan 3.6 sürümü yazıldı.")

# Explicit standalone dependency block: the original Gradle file may not contain a standard dependencies block.
with gradle.open("a", encoding="utf-8") as f:
    f.write("\n\ndependencies {\n    implementation(\"com.google.android.gms:play-services-code-scanner:16.1.0\")\n}\n")


# ---------------- 3.8 UI PATCH ----------------
from pathlib import Path as _Path
_main_file = _Path("app/src/main/java/com/ahmo18/mobilcuzdan/MainActivity.kt")
if _main_file.exists():
    _k = _main_file.read_text(encoding="utf-8")
    if "private lateinit var screenContainer: LinearLayout" not in _k:
        _k = _k.replace(
            "private lateinit var root: LinearLayout",
            "private lateinit var root: LinearLayout\n    private lateinit var screenContainer: LinearLayout",
            1
        )
    if "private val sessionGreeting" not in _k:
        _k = _k.replace(
            "private lateinit var root: LinearLayout",
            "private lateinit var root: LinearLayout\n    private val sessionGreeting = listOf(\"Merhaba 👋\", \"Tekrar hoş geldin 👋\", \"Cüzdanın seni bekliyor ✨\", \"Yeniden hoş geldin!\").random()",
            1
        )
    _old_screen = '''        setContentView(ScrollView(this).apply {
            isFillViewport = true
            overScrollMode = ScrollView.OVER_SCROLL_NEVER
            // Donanım hızlandırması açık kalsın; yazılımsal çizim kaydırmayı yavaşlatıyordu.
            background = ParticleGradientDrawable()
            addView(root)
        })'''
    _new_screen = '''        val scrollArea = ScrollView(this).apply {
            isFillViewport = true
            overScrollMode = ScrollView.OVER_SCROLL_NEVER
            background = ParticleGradientDrawable()
            addView(root)
        }
        screenContainer = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setBackgroundColor(Color.rgb(8,22,72))
        }
        screenContainer.addView(scrollArea, LinearLayout.LayoutParams(-1, 0, 1f))
        setContentView(screenContainer)
        if (!idToken.isNullOrBlank()) bottomNav()'''
    if _old_screen in _k:
        _k = _k.replace(_old_screen, _new_screen, 1)
    else:
        raise SystemExit("3.8 patch: baseScreen yapısı beklenen biçimde bulunamadı.")
    _k = _k.replace('baseScreen("Merhaba 👋")', 'baseScreen(sessionGreeting)')
    _k = _k.replace(
        'text = title; textSize = 25f; setTextColor(Color.rgb(31,43,48))',
        'text = title; textSize = 25f; setTextColor(if (title == sessionGreeting) Color.WHITE else Color.rgb(31,43,48))'
    )
    _k = _k.replace(
        'text=if(balanceHidden) "•••••• ₺" else String.format("%.2f ₺",currentBalance); textSize=31f; typeface=Typeface.DEFAULT_BOLD; setTextColor(Color.WHITE)',
        'text=if(balanceHidden) "•••••• ₺" else String.format("%.2f ₺",currentBalance); textSize=31f; typeface=Typeface.DEFAULT_BOLD; setTextColor(Color.BLACK)'
    )
    _k = _k.replace(
        'root.addView(bar,LinearLayout.LayoutParams(-1,-2).apply { topMargin=18; bottomMargin=8 })',
        'screenContainer.addView(bar,LinearLayout.LayoutParams(-1,-2).apply { topMargin=6; bottomMargin=8; leftMargin=20; rightMargin=20 })'
    )
    _k = re.sub(r'(?m)^\s*bottomNav\(\)\s*$', '', _k)
    _k = re.sub(
        r'(?m)^\s*button\("←\s*(?:Ana sayfaya dön|Cüzdana dön|Yönetim paneline dön)"\)\s*\{[^\n]*\}\s*\n?',
        '',
        _k
    )
    _main_file.write_text(_k, encoding="utf-8")
