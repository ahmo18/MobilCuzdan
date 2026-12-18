# Mobil Cüzdan 2.2

Firebase Authentication ve Cloud Firestore kullanan Android demo cüzdanı.

## 2.2 özellikleri
- E-posta/şifre ile Firebase girişi
- Firebase UID ile RFID kart eşleştirme
- Bakiye ve işlem geçmişi
- Para yükleme talebi oluşturma
- Yönetici panelinden talepleri onaylama/reddetme
- Kart UID ile kullanıcılar arası demo transfer
- Demo bağış işlemi ve bağış kayıtları
- Yönetici kullanıcı listesi ve bakiye düzenleme
- Profil ve hesap bilgileri
- Yenilenen kart tabanlı arayüz

## Yönetici hesabı
Firestore'da `ayarlar/uygulama` belgesi yoksa ilk giriş yapan Firebase hesabı `adminUid` alanına kaydedilir ve yönetici olur. Bu nedenle ilk açılışta uygulamaya önce proje sahibinin hesabıyla giriş yapılmalıdır.

## Firestore alanları
`kartlar` belgelerinde `uid` (string), `authUid` (string), `bakiye` (number) bulunmalıdır. İşlem geçmişi `islemler` koleksiyonunda `uid` alanına göre okunur. Para yükleme talepleri `yuklemeTalepleri`, bağışlar `bagislar` koleksiyonuna yazılır.

## Demo uyarısı
Bu sürüm gösterim amaçlıdır. Transfer, bağış ve yönetici işlemleri doğrudan istemciden Firestore'a yazılır; üretim ortamında güvenli değildir. Gerçek para veya hassas veri için kullanılmamalıdır.

## APK
GitHub Actions `main` dalına push yapıldığında veya elle çalıştırıldığında `MobilCuzdan-APK` artifact'ini üretir.
