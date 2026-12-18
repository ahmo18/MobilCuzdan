# Mobil Cüzdan

Firebase tabanlı Android demo uygulaması.

## Özellikler
- Firebase Authentication ile e-posta/şifre girişi
- Firebase Auth UID üzerinden RFID kart eşleştirmesi (`kartlar.authUid`)
- Bakiye görüntüleme
- Son işlem kayıtlarını görüntüleme (`islemler.uid`)
- Yönetici onayına gönderilen para yükleme talebi (`yuklemeTalepleri`)

Para yükleme talebi oluşturmak kart bakiyesini değiştirmez. Talep `beklemede` durumuyla kaydedilir; yönetici gerçek yüklemeyi ayrıca doğrulamalıdır.

## Firebase
Proje kimliği: `pos-sistemi-8c7be`. Kart belgesinde `uid` (string), `authUid` (string) ve `bakiye` (number) alanları bulunmalıdır. İşlem geçmişi `islemler` koleksiyonunda `uid` alanına göre sorgulanır.

## Derleme
GitHub Actions, `main` dalına push yapıldığında veya Actions sekmesinden elle çalıştırıldığında APK üretir. Artifact adı `MobilCuzdan-APK` olur.

## Güvenlik
Mevcut Firestore kuralları tüm oturum açmış kullanıcılara genel okuma/yazma izni veriyorsa uygulama gerçek para veya kişisel veri için kullanılmamalıdır. Gerçek para yükleme, transfer ve bağış işlemleri güvenilir sunucu tarafı doğrulaması ve kullanıcı bazlı Firestore Rules tamamlanmadan açılmamalıdır.

Para yükleme talebi ekranında 1–50.000 TL arası tutar girilebilir; yöntem olarak nakit, banka havalesi veya diğer seçilebilir. Talepler `beklemede` durumuyla kaydedilir.
