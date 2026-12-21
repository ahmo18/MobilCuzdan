# MobilCuzdan API - Render kurulumu

Bu servis mevcut Firebase projesini ve Firestore verilerini kullanır. Yeni veritabanı oluşturmaz.

## Render kurulumu
1. Render hesabında **New > Blueprint** seçip bu GitHub deposunu bağla.
2. Render, kökteki `render.yaml` dosyasını okuyup `mobilcuzdan-api` servisini oluşturur.
3. İstenen iki gizli ortam değişkenini tanımla:
   - `FIREBASE_SERVICE_ACCOUNT`: Firebase projesindeki sunucu servis hesabının JSON anahtarının tamamı.
   - `KASA_ACCESS_CODE`: Kasaya giriş için yeni ve gizli bir kod.
4. Ücretsiz planı seçerek dağıtımı başlat. Dağıtım tamamlanınca Render bir `onrender.com` adresi verir.

## Önemli güvenlik
- Servis hesabı JSON anahtarını GitHub'a, sohbete veya uygulama koduna koyma. Yalnızca Render ortam değişkenine gir.
- Önceki Firebase Functions kaynak dosyasında kasa erişim kodu sabit metin olarak bulunuyordu. Bu kodu artık kullanma; yeni bir kod belirle.
- Bu ücretsiz servis uykuya geçebilir. İlk istek gecikebilir ve servis yeniden başlatılabilir.
- Bu proje demo cüzdanıdır. Gerçek para, gerçek kart veya gerçek ödeme işlemleri için kullanma.
