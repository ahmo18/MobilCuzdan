from pathlib import Path

src = Path("app/src/main/java/com/ahmo18/mobilcuzdan/MainActivity.kt")
s = src.read_text(encoding="utf-8")
repls = [
    ('    private var cardUid: String? = null\n', '    private var cardUid: String? = null\n    private var firebaseUid: String? = null\n'),
    ('                val token = idToken ?: error("Oturum bulunamadı")\n                val query = JSONObject()', '                val token = idToken ?: error("Oturum bulunamadı")\n                val currentUid = authUid(token)\n                firebaseUid = currentUid\n                val query = JSONObject()'),
    ('.put("value", JSONObject().put("stringValue", authUid(token)))))', '.put("value", JSONObject().put("stringValue", currentUid))))'),
    ('        button("Yenile") { loadWallet() }\n', '        button("Para yükleme talebi oluştur") { showTopUpDialog() }\n        button("Yenile") { loadWallet() }\n'),
    ('        note("Para gönderme ve bağış özellikleri, güvenli sunucu tarafı işlem doğrulaması eklendikten sonra açılacak.")\n', '        note("Para yükleme talepleri yönetici onayı bekler. Talep oluşturmak bakiyeni değiştirmez.")\n        note("Para gönderme ve bağış özellikleri, güvenli sunucu tarafı işlem doğrulaması eklendikten sonra açılacak.")\n'),
]
for old, new in repls:
    if old not in s:
        raise SystemExit("Beklenen Kotlin bölümü bulunamadı: " + old[:80])
    s = s.replace(old, new, 1)

methods = r"""
    private fun showTopUpDialog() {
        val amountInput = EditText(this).apply {
            hint = "Tutar (TL)"
            inputType = android.text.InputType.TYPE_CLASS_NUMBER or android.text.InputType.TYPE_NUMBER_FLAG_DECIMAL
        }
        val method = Spinner(this).apply {
            adapter = ArrayAdapter(this@MainActivity, android.R.layout.simple_spinner_dropdown_item,
                listOf("Nakit", "Banka havalesi", "Diğer"))
        }
        val layout = LinearLayout(this).apply {
            orientation = LinearLayout.VERTICAL
            setPadding(40, 12, 40, 0)
            addView(amountInput)
            addView(method)
        }
        val dialog = android.app.AlertDialog.Builder(this)
            .setTitle("Para yükleme talebi")
            .setMessage("Yüklemek istediğin tutarı ve yöntemi seç. Talep yönetici onayına gönderilir.")
            .setView(layout)
            .setNegativeButton("Vazgeç", null)
            .setPositiveButton("Talep oluştur", null)
            .create()
        dialog.setOnShowListener {
            dialog.getButton(android.app.AlertDialog.BUTTON_POSITIVE).setOnClickListener {
                val amount = amountInput.text.toString().replace(',', '.').toDoubleOrNull()
                if (amount == null || amount <= 0.0 || amount > 50000.0) {
                    amountInput.error = "1 ile 50.000 TL arasında geçerli bir tutar gir."
                    return@setOnClickListener
                }
                dialog.dismiss()
                submitTopUpRequest(amount, method.selectedItem.toString())
            }
        }
        dialog.show()
    }

    private fun submitTopUpRequest(amount: Double, method: String) {
        val token = idToken ?: run {
            Toast.makeText(this, "Oturum bulunamadı. Tekrar giriş yap.", Toast.LENGTH_LONG).show()
            return
        }
        val uid = cardUid ?: return
        val auth = firebaseUid ?: return
        Toast.makeText(this, "Talep gönderiliyor...", Toast.LENGTH_SHORT).show()
        thread {
            try {
                val fields = JSONObject()
                    .put("uid", JSONObject().put("stringValue", uid))
                    .put("authUid", JSONObject().put("stringValue", auth))
                    .put("miktar", JSONObject().put("doubleValue", amount))
                    .put("yontem", JSONObject().put("stringValue", method))
                    .put("durum", JSONObject().put("stringValue", "beklemede"))
                    .put("tarih", JSONObject().put("timestampValue", java.time.Instant.now().toString()))
                val body = JSONObject().put("fields", fields)
                request(
                    "https://firestore.googleapis.com/v1/projects/\${BuildConfig.FIREBASE_PROJECT_ID}/databases/(default)/documents/yuklemeTalepleri",
                    "POST", body.toString(), token
                )
                runOnUiThread {
                    Toast.makeText(this, "Talebin oluşturuldu. Yönetici onayı bekleniyor.", Toast.LENGTH_LONG).show()
                }
            } catch (ex: Exception) {
                runOnUiThread {
                    Toast.makeText(this, "Talep gönderilemedi: \${ex.message}", Toast.LENGTH_LONG).show()
                }
            }
        }
    }

"""
methods = methods.replace("\\$", "$")
marker = '    private fun request(url: String, method: String, body: String, token: String? = null): JSONObject {'
if marker not in s:
    raise SystemExit("request() metodu bulunamadı")
s = s.replace(marker, methods + marker, 1)
src.write_text(s, encoding="utf-8")

gradle = Path("app/build.gradle.kts")
g = gradle.read_text(encoding="utf-8")
g = g.replace("versionCode = 1", "versionCode = 2").replace('versionName = "1.0"', 'versionName = "1.1"')
gradle.write_text(g, encoding="utf-8")
print("Para yükleme talebi özelliği uygulandı.")
