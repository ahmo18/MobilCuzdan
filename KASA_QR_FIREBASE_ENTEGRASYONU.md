# Kasa QR Odeme + Mobil Cuzdan Firebase Entegrasyonu

Bu klasor, POS masaustu uygulamasina QR ile odeme ve Android mobil cuzdan uygulamasi eklemek icin hazirlanan entegrasyonun GitHub notlaridir.

## Hazirlanan bilesenler

- Python POS uygulamasinda ayri Kasa Girisi.
- Kasa kimliginin yerel dosyada degil Firebase Firestore'da tutulmasi.
- Genel IP adresine gore kasa hesabi bulma veya olusturma.
- POS tarafinda tutar ve sepet bilgisiyle tek kullanimlik QR odeme istegi olusturma.
- Android tarafinda Firebase e-posta/sifre girisi, bakiye goruntuleme ve QR tarama.
- Cloud Functions uzerinden QR odemesini dogrulama ve bakiyeyi sunucu tarafinda guncelleme.
- GitHub Actions ile Android debug APK derleme akisi.

## Proje dosyalari

Tam Android/Firebase proje paketi ve guncellenmis Python POS kaynak kodu, bu commit ile birlikte verilen sohbet eklerinde bulunur. Bu dokuman tek basina calisan kaynak kod paketi degildir.

## Firebase kurulumu

1. Firebase Authentication icinde Email/Password girisini etkinlestirin.
2. Firestore veritabaninin etkin oldugunu kontrol edin.
3. Android uygulamasini Firebase'e `com.ahmo.mobilcundan` paket kimligiyle ekleyin.
4. Firebase Android uygulamasinin `google-services.json` dosyasini Android projesinin `app/` klasorune koyun.
5. Cloud Functions icin Blaze planini etkinlestirin.
6. Kasa giris kodunu kaynak koda yazmayin. Firebase CLI ile gizli deger olarak tanimlayin:

```bash
firebase functions:secrets:set KASA_ACCESS_CODE
firebase deploy --only functions
```

## Firestore koleksiyonlari

Entegrasyon su koleksiyonlari kullanir:

- `kasalar`: kasa hesabi ve kasa paraustu bakiyesi.
- `kasa_ip_index`: hashlenmis genel IP adresinden kasa kimligine esleme.
- `qr_odemeler`: kisa omurlu QR odeme talepleri.
- Var olan `kartlar` ve `islemler` koleksiyonlari: kart bakiyesi ve islem kaydi.

Yeni koleksiyonlar ilk belge yazildiginda Firestore tarafindan otomatik olusur.

## Guvenlik notlari

- Kasa erisim kodunu GitHub'a veya kaynak koda eklemeyin.
- Firestore kurallarini mevcut yonetici/rol izinlerini silerek degistirmeyin. Ornek kurallari mevcut kurallarla birlestirin.
- QR kodun icinde tutara guvenilmez; odeme tutari Firestore'daki bekleyen islemden okunur.
- Bu entegrasyon test edilmeden gercek para veya hassas verilerle kullanilmamalidir.
