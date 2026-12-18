from pathlib import Path

# 2.2: replace the demo activity with the expanded wallet/admin experience.
source = r'''package com.ahmo18.mobilcuzdan

import android.app.Activity
import android.os.Bundle
import android.graphics.Typeface
import android.graphics.Color
import android.view.Gravity
import android.widget.*
import org.json.JSONObject
import org.json.JSONArray
import java.net.HttpURLConnection
import java.net.URL
import java.net.URLEncoder
import java.time.Instant
import kotlin.concurrent.thread

class MainActivity : Activity() {
    private var idToken: String? = null
    private var firebaseUid: String? = null
    private var accountEmail: String? = null
    private var cardUid: String? = null
    private var cardDocument: String? = null
    private var currentBalance = 0.0
    private var isAdmin = false
    private lateinit var root: LinearLayout
    private val purple = Color.rgb(0, 150, 160)
    private val dark = Color.rgb(19, 35, 48)
    private val bg = Color.rgb(239, 248, 248)
    private val apiBase get() = "https://firestore.googleapis.com/v1/projects/" + BuildConfig.FIREBASE_PROJECT_ID + "/databases/(default)/documents"

    override fun onCreate(savedInstanceState: Bundle?) {
        super.onCreate(savedInstanceState)
        showLogin()
    }

    private fun panel(color: Int, radius: Float = 22f): android.graphics.drawable.GradientDrawable =
        android.graphics.drawable.GradientDrawable().apply { setColor(color); cornerRadius = radius }

    private fun baseScreen(title: String) {
        root = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(20, 18, 20, 28)
            setBackgroundColor(Color.rgb(246,243,236))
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
        setContentView(ScrollView(this).apply { isFillViewport = true; addView(root) })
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
            setTextColor(Color.rgb(39,52,53))
            setHintTextColor(Color.rgb(142,148,139))
            background = android.graphics.drawable.GradientDrawable().apply {
                setColor(Color.rgb(255,255,252))
                cornerRadius = 15f
                setStroke(2, Color.rgb(218,218,205))
            }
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
        val pass = field("Şifre", password = true)
        root.addView(email, LinearLayout.LayoutParams(-1,58).apply { topMargin=7; bottomMargin=7 }); root.addView(pass, LinearLayout.LayoutParams(-1,58).apply { topMargin=7; bottomMargin=7 })
        val status = TextView(this).apply { textSize=13f; setTextColor(Color.rgb(205,75,75)); setPadding(3,10,3,4) }
        root.addView(status)
        button("Giriş yap  →") {
            val e=email.text.toString().trim(); val p=pass.text.toString()
            if(e.isBlank() || p.isBlank()){ status.text="E-posta ve şifre gerekli."; return@button }
            status.setTextColor(Color.rgb(0,125,135)); status.text="Hesabın kontrol ediliyor..."
            thread {
                try {
                    val result=firebaseLogin(e,p); idToken=result.getString("idToken"); accountEmail=e
                    firebaseUid=authUid(idToken!!)
                    runOnUiThread { loadWallet() }
                } catch(ex:Exception) { runOnUiThread { status.text="Giriş başarısız: "+ex.message } }
            }
        }
        button("Yeni hesap oluştur") { showRegister() }
        note("Mobil Cüzdan • Demo sürümü",11f)
    }

    private fun showRegister() {
        baseScreen("Hesap oluştur")
        cardBox("Cüzdanını oluştur.", true)
        section("YENİ HESAP BİLGİLERİ")
        val email = field("E-posta")
        email.inputType = android.text.InputType.TYPE_TEXT_VARIATION_EMAIL_ADDRESS or android.text.InputType.TYPE_CLASS_TEXT
        val rfid = field("RFID kart ID'si (zorunlu)")
        val pass = field("Şifre (en az 6 karakter)", password = true)
        val confirm = field("Şifreyi tekrar gir", password = true)
        listOf(email,rfid,pass,confirm).forEach { root.addView(it, LinearLayout.LayoutParams(-1,58).apply { topMargin=7; bottomMargin=7 }) }
        val status = TextView(this).apply { textSize=13f; setTextColor(Color.rgb(170,65,75)); setPadding(3,10,3,4) }
        root.addView(status)
        button("Hesabı oluştur  →") {
            val e=email.text.toString().trim()
            val cardId=rfid.text.toString().trim().uppercase()
            val p=pass.text.toString()
            val p2=confirm.text.toString()
            if(!e.contains("@") || !e.contains(".")) { status.text="Geçerli bir e-posta adresi gir."; return@button }
            if(cardId.isBlank()) { status.text="RFID kart ID'si zorunludur."; return@button }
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
                    val auth=account.getString("localId")
                    val existing=queryDocs(query("kartlar","uid",cardId,2),token)
                    val linked=existing.firstOrNull { doc ->
                        val savedAuth=stringValue(doc.optJSONObject("fields") ?: JSONObject(),"authUid")
                        savedAuth.isNotBlank()
                    }
                    if(linked!=null) {
                        request("https://identitytoolkit.googleapis.com/v1/accounts:delete?key="+BuildConfig.FIREBASE_API_KEY,
                            "POST",JSONObject().put("idToken",token).toString())
                        throw Exception("Bu RFID kart ID'si zaten başka bir hesaba bağlı.")
                    }
                    val newCardUid=cardId
                    val unlinked=existing.firstOrNull()
                    val documentName: String
                    if(unlinked!=null) {
                        documentName=unlinked.optString("name")
                        if(documentName.isBlank()) error("Mevcut kart belgesi okunamadı.")
                        val updates=JSONObject()
                            .put("authUid",strField(auth))
                            .put("email",strField(e))
                        patchFields(documentName,updates,listOf("authUid","email"),token)
                    } else {
                        val documentId="kart_"+newCardUid
                        val fields=JSONObject()
                            .put("uid",strField(newCardUid))
                            .put("authUid",strField(auth))
                            .put("email",strField(e))
                            .put("bakiye",numField(0.0))
                            .put("olusturmaTarihi",timeField())
                        val created=request(apiBase+"/kartlar?documentId="+URLEncoder.encode(documentId,"UTF-8"),
                            "POST",JSONObject().put("fields",fields).toString(),token)
                        documentName=created.optString("name",apiBase+"/kartlar/"+documentId)
                    }
                    idToken=token
                    accountEmail=e
                    firebaseUid=auth
                    cardUid=newCardUid
                    cardDocument=documentName
                    currentBalance=0.0
                    runOnUiThread { loadWallet() }
                } catch(ex:Exception) {
                    runOnUiThread { status.text="Hesap oluşturulamadı: "+ex.message }
                }
            }
        }
        button("←  Giriş ekranına dön") { showLogin() }
        note("Yeni hesap açıldığında otomatik olarak sıfır bakiyeli bir cüzdan oluşturulur.",11f)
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

    private fun claimOrCheckAdmin(token: String, auth: String): Boolean {
        val path = apiBase + "/ayarlar/uygulama"
        return try {
            val config = request(path, "GET", null, token)
            val saved = config.optJSONObject("fields")?.optJSONObject("adminUid")?.optString("stringValue") ?: ""
            saved == auth
        } catch (e: Exception) {
            if (e.message?.contains("404") == true || e.message?.contains("NOT_FOUND") == true) {
                val fields = JSONObject().put("adminUid", strField(auth))
                val body = JSONObject().put("fields", fields)
                request(apiBase + "/ayarlar?documentId=uygulama", "POST", body.toString(), token)
                true
            } else {
                false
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
                isAdmin = claimOrCheckAdmin(token, auth)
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
        note(if(isAdmin) "Yönetici hesabı" else "Cüzdanına genel bakış",13f)
        val balanceCard=LinearLayout(this).apply {
            orientation=LinearLayout.VERTICAL; setPadding(21,20,21,20)
            background=android.graphics.drawable.GradientDrawable(android.graphics.drawable.GradientDrawable.Orientation.TL_BR,intArrayOf(Color.rgb(49,38,75),Color.rgb(111,78,160),Color.rgb(143,105,187))).apply { cornerRadius=25f }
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
        note("Mobil Cüzdan • 3.0 Demo",10f)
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
        section("HESAP TÜRÜ"); cardBox(if(isAdmin) "Yönetici" else "Standart kullanıcı")
        note("Firebase kullanıcı kimliği: " + (firebaseUid ?: "-"), 10f)
        note("Hesap bilgileri Firebase'den alınır.")
        button("←    Cüzdana dön") { loadWallet() }
        button("⇥    Çıkış yap") { logout() }
    }
    private fun logout() {
        idToken = null
        firebaseUid = null
        accountEmail = null
        cardUid = null
        cardDocument = null
        currentBalance = 0.0
        isAdmin = false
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
        AlertDialogBuilder("Para gönder", "Demo transferi: alıcının kart UID'sini gir.", layout) {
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
        AlertDialogBuilder("Bağış yap", "Bu işlem demo bağışı olarak kaydedilir.", layout) {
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
            writes.put(updateWrite(newDocumentName("islemler"), transactionFields(cardUid!!, "Bağış", amount, cause + " (demo)", next, timestamp)))
            writes.put(updateWrite(newDocumentName("bagislar"), JSONObject()
                .put("uid", strField(cardUid!!))
                .put("kategori", strField(cause))
                .put("miktar", numField(amount))
                .put("tarih", JSONObject().put("timestampValue", timestamp))))
            commitWrites(writes, token)
        }) { error ->
            if (error == null) {
                toast("Bağış demo kaydı oluşturuldu.")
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
                    cardBox("Demo bağış toplamı\n"+String.format("%.2f ₺",donations))
                    section("YÖNETİM ARAÇLARI")
                    button("♙    Kullanıcıları yönet") { showUsers() }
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
    private fun showUsers() {
        baseScreen("Kullanıcılar")
        note("Kart UID'si veya e-posta ile ara. Bir kullanıcıya dokunarak bakiyesini düzenleyebilirsin.")
        val search = field("Kart UID veya e-posta ara")
        root.addView(search, LinearLayout.LayoutParams(-1,56).apply { topMargin=5; bottomMargin=8 })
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
                                setOnClickListener { showAdjustDialog(uid,balance) }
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
                                text=String.format("%.2f ₺",balance)+"     •     Bakiyeyi düzenle  ✎"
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
    private fun showAdjustDialog(uid: String, oldBalance: Double) {
        val amount = field("Yeni bakiye (TL)", numeric = true)
        amount.setText(oldBalance.toString())
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(32, 8, 32, 0)
            addView(amount)
        }
        AlertDialogBuilder("Bakiye düzenle", "Kart: " + uid, layout) {
            val value = amount.text.toString().replace(',', '.').toDoubleOrNull()
            if (value == null || value < 0) toast("Geçerli bir bakiye gir.")
            else adjustBalance(uid, value)
        }
    }

    private fun adjustBalance(uid: String, value: Double) {
        runTask({
            val token = idToken ?: error("Oturum yok")
            val doc = queryDocs(query("kartlar", "uid", uid, 1), token).firstOrNull()
                ?: error("Kart bulunamadı.")
            val oldBalance = numberValue(doc.optJSONObject("fields") ?: JSONObject(), "bakiye")
            val difference = value - oldBalance
            val type = if (difference >= 0) "Yönetici bakiye artışı" else "Yönetici bakiye azalışı"
            val description = "Önceki: " + String.format("%.2f ₺", oldBalance) + " • Yeni: " + String.format("%.2f ₺", value)
            val timestamp = Instant.now().toString()
            val writes = JSONArray()
            writes.put(updateWrite(doc.optString("name"), JSONObject().put("bakiye", numField(value)), listOf("bakiye")))
            writes.put(updateWrite(newDocumentName("islemler"), transactionFields(uid, type, kotlin.math.abs(difference), description, value, timestamp)))
            writes.put(updateWrite(newDocumentName("yonetici_islemleri"), JSONObject()
                .put("adminUid", strField(firebaseUid ?: ""))
                .put("kartUid", strField(uid))
                .put("eskiBakiye", numField(oldBalance))
                .put("yeniBakiye", numField(value))
                .put("fark", numField(difference))
                .put("tarih", JSONObject().put("timestampValue", timestamp))))
            commitWrites(writes, token)
        }) { error ->
            if (error == null) {
                toast("Bakiye güncellendi.")
                showUsers()
            } else toast("Bakiye güncellenemedi: " + error.message)
        }
    }

    private data class TransactionItem(val type: String, val amount: Double, val description: String, val date: String)

    private fun loadHistory(token: String, uid: String): List<TransactionItem> {
        val docs = queryDocs(query("islemler", "uid", uid, 30), token)
        return docs.map { doc ->
            val f = doc.optJSONObject("fields") ?: JSONObject()
            val type = stringValue(f, "islem").ifBlank { "İşlem" }
            val amount = numberValue(f, "miktar")
            val description = stringValue(f, "aciklama")
            val rawDate = f.optJSONObject("tarih")?.optString("timestampValue") ?: stringValue(f, "tarih")
            val date = if (rawDate.isBlank()) "" else rawDate.replace("T", " ").substringBefore(".").removeSuffix("Z")
            TransactionItem(type, amount, description, date)
        }.sortedByDescending { it.date }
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
        val id = "demo_" + System.currentTimeMillis().toString() + "_" + (0..999999).random()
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
        val id = "demo_" + System.currentTimeMillis().toString() + "_" + (0..9999).random()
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
            val message = try { JSONObject(text).optJSONObject("error")?.optString("message") ?: text } catch (_: Exception) { text }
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
                        'setBackgroundColor(Color.rgb(28,76,220))')
source = source.replace('setColor(Color.rgb(31,43,48))', 'setColor(Color.WHITE)')
source = source.replace('setTextColor(Color.rgb(105,111,108))', 'setTextColor(Color.rgb(238,243,255))')
source = source.replace('setTextColor(Color.rgb(40,112,91))', 'setTextColor(Color.WHITE)')
source = source.replace('setTextColor(Color.rgb(39,52,53))', 'setTextColor(Color.rgb(25,39,75))')
source = source.replace('setHintTextColor(Color.rgb(142,148,139))', 'setHintTextColor(Color.rgb(115,128,158))')
source = source.replace('Color.rgb(218,218,205)', 'Color.rgb(220,228,248)')
source = source.replace('intArrayOf(Color.rgb(20,43,54), Color.rgb(24,91,91), Color.rgb(39,130,111))',
                        'intArrayOf(Color.WHITE, Color.WHITE, Color.WHITE)')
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

res = Path("app/src/main/res")
(res / "drawable").mkdir(parents=True, exist_ok=True)
icon = r"""<?xml version="1.0" encoding="utf-8"?>
<vector xmlns:android="http://schemas.android.com/apk/res/android"
    android:width="108dp" android:height="108dp"
    android:viewportWidth="108" android:viewportHeight="108">
    <path android:fillColor="#210B68" android:strokeColor="#762BFF" android:strokeWidth="3"
        android:pathData="M18,2H90A16,16 0,0 1,106 18V90A16,16 0,0 1,90 106H18A16,16 0,0 1,2 90V18A16,16 0,0 1,18 2Z"/>
    <path android:fillColor="#4D16C9" android:pathData="M14,15h8v8h-8zM83,13h8v8h-8zM91,43h5v5h-5zM10,69h6v6h-6zM82,91h7v7h-7z"/>
    <path android:fillColor="#FFB51B" android:strokeColor="#17102D" android:strokeWidth="2.4"
        android:pathData="M43,13A14,14 0,1 1,43 41A14,14 0,1 1,43 13Z"/>
    <path android:fillColor="#FF9F13" android:strokeColor="#D96B0C" android:strokeWidth="1.5"
        android:pathData="M43,17A10,10 0,1 1,43 37A10,10 0,1 1,43 17Z"/>
    <path android:fillColor="#FFB51B" android:strokeColor="#17102D" android:strokeWidth="2.4"
        android:pathData="M63,10A15,15 0,1 1,63 40A15,15 0,1 1,63 10Z"/>
    <path android:fillColor="#FF9F13" android:strokeColor="#D96B0C" android:strokeWidth="1.5"
        android:pathData="M63,14A11,11 0,1 1,63 36A11,11 0,1 1,63 14Z"/>
    <path android:fillColor="#FFB51B" android:strokeColor="#17102D" android:strokeWidth="2.4"
        android:pathData="M82,28A13,13 0,1 1,82 54A13,13 0,1 1,82 28Z"/>
    <path android:fillColor="#FF9F13" android:strokeColor="#D96B0C" android:strokeWidth="1.4"
        android:pathData="M82,32A9,9 0,1 1,82 50A9,9 0,1 1,82 32Z"/>
    <path android:fillColor="#71320A" android:pathData="M41,19h4v13h-4zM37,22h12v2h-12zM36,27h13v2h-13zM60,16h4v13h-4zM56,19h12v2h-12zM55,24h13v2h-13z"/>
    <path android:fillColor="#FFFFFF" android:strokeColor="#100D2B" android:strokeWidth="3.2"
        android:strokeLineJoin="round"
        android:pathData="M10,34H23L31,68Q33,76 41,76H73Q80,76 83,68L90,49H29L27,40H10Z"/>
    <path android:fillColor="#160D35" android:pathData="M37,52h10l2,12H40zM53,52h10l-1,12H52zM69,52h10l-3,12H67z"/>
    <path android:fillColor="#FFFFFF" android:strokeColor="#100D2B" android:strokeWidth="2"
        android:pathData="M35,79A7,7 0,1 1,35 93A7,7 0,1 1,35 79Z"/>
    <path android:fillColor="#D9C8FF" android:pathData="M37,82A4,4 0,1 1,37 90A4,4 0,1 1,37 82Z"/>
    <path android:fillColor="#FFFFFF" android:strokeColor="#100D2B" android:strokeWidth="2"
        android:pathData="M68,79A7,7 0,1 1,68 93A7,7 0,1 1,68 79Z"/>
    <path android:fillColor="#D9C8FF" android:pathData="M70,82A4,4 0,1 1,70 90A4,4 0,1 1,70 82Z"/>
    <path android:fillColor="#1747F5" android:strokeColor="#080D39" android:strokeWidth="2.8"
        android:strokeLineJoin="round"
        android:pathData="M66,69L88,53Q92,50 95,55L103,68Q106,72 101,76L79,93Q75,96 72,91L64,77Q62,73 66,69Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M80,67C85,71 85,76 81,81L78,78C81,74 81,71 77,69Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M85,62C93,69 93,78 86,85L83,82C89,76 89,70 82,65Z"/>
    <path android:fillColor="#FFFFFF" android:pathData="M90,58C101,68 101,81 91,90L88,87C97,79 97,69 87,61Z"/>
</vector>
"""
(res / "drawable" / "ic_launcher.xml").write_text(icon, encoding="utf-8")
(res / "drawable" / "ic_launcher_foreground.xml").write_text(icon, encoding="utf-8")
(res / "mipmap").mkdir(parents=True, exist_ok=True)
(res / "mipmap" / "ic_launcher.xml").write_text(icon, encoding="utf-8")
(res / "values").mkdir(parents=True, exist_ok=True)
(res / "values" / "launcher_colors.xml").write_text(
    '<resources><color name="launcher_bg">#210B68</color></resources>', encoding="utf-8")
adaptive = res / "mipmap-anydpi-v26"
adaptive.mkdir(parents=True, exist_ok=True)
(adaptive / "ic_launcher.xml").write_text(r"""<?xml version="1.0" encoding="utf-8"?>
<adaptive-icon xmlns:android="http://schemas.android.com/apk/res/android">
    <background android:drawable="@color/launcher_bg"/>
    <foreground android:drawable="@drawable/ic_launcher_foreground"/>
</adaptive-icon>
""", encoding="utf-8")

manifest = Path("app/src/main/AndroidManifest.xml")
if manifest.exists():
    m = manifest.read_text(encoding="utf-8")
    import re
    m = re.sub(r'android:(?:roundIcon|icon)="[^"]+"', '', m)
    m = re.sub(r'(<application\b)', r'\1 android:icon="@mipmap/ic_launcher" android:roundIcon="@mipmap/ic_launcher"', m, count=1)
    manifest.write_text(m, encoding="utf-8")


gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
import re
g = re.sub(r'versionCode\s*=\s*\d+', 'versionCode = 31', g)
g = re.sub(r'versionName\s*=\s*"[^"]+"', 'versionName = "3.0"', g)
gradle.write_text(g, encoding="utf-8")
print("Mobil Cüzdan 3.0 teslim sürümü yazıldı.")
