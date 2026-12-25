# Mobil Cüzdan 2.2

Firebase Authentication ve Cloud Firestore kullanan Android demo cüzdanı.

## Özellikler
- E-posta/şifre ile Firebase girişi
- Firebase UID ile kart eşleştirme
- Bakiye ve işlem geçmişi
- Kullanıcılar arası demo transfer
- Demo bağış işlemi
- Yönetici kullanıcı listesi ve bakiye düzenleme
- Profil ve hesap bilgileri
- Yenilenmiş kart tabanlı arayüz

Para yükleme talebi ve ödeme yöntemi akışı kaldırılmıştır. Demo bakiyeleri yönetici panelinden düzenlenir.

## Yönetici hesabı
Firestore'da `ayarlar/uygulama` belgesi yoksa ilk giriş yapan Firebase hesabı `adminUid` alanına kaydedilir ve yönetici olur. İlk açılışta önce proje sahibinin hesabıyla giriş yapılmalıdır.

## Firestore alanları
`kartlar` belgelerinde `uid` (string), `authUid` (string), `bakiye` (number) bulunmalıdır. İşlem geçmişi `islemler` koleksiyonunda `uid` alanına göre okunur. Bağışlar `bagislar` koleksiyonuna yazılır.

## Demo uyarısı
Bu sürüm gösterim amaçlıdır. Transfer, bağış ve yönetici işlemleri doğrudan istemciden Firestore'a yazılır; üretim ortamında güvenli değildir. Gerçek para veya hassas veri için kullanılmamalıdır.

## APK
GitHub Actions `main` dalına push yapıldığında `MobilCuzdan-APK` artifact'ini üretir.


## Güncel proje durumu

- Sürüm geçmişi, doğrulanmış işler ve bekleyen testler: [PROJECT_AUDIT.md](PROJECT_AUDIT.md)
- Windows kasa uygulaması ve EXE oluşturma dosyaları: [windows/](windows/)
- Windows kasa Python kaynak sürümü: **3.7.1**
- Android APK sürümü: **3.7**

Windows kasa uygulamasında gerçek hesap e-postaları yerel `windows/mobilcuzdan_config.json` dosyasından okunur. Örnek yapılandırma depodadır; gerçek yapılandırma Git'e eklenmez.
