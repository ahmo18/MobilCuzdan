# Windows Kasa Uygulaması

Python kaynak sürümü: **3.7.1**. Bu, Windows kasa uygulamasının Python sürümüdür; Android APK sürümünü değiştirmez.

## İlk kurulum

1. `mobilcuzdan_config.example.json` dosyasını `mobilcuzdan_config.json` olarak kopyalayın.
2. Yerel `mobilcuzdan_config.json` içindeki `kasa_email` ve `bas_yonetici_email` alanlarını kendi Firebase hesaplarınızla doldurun. Bu dosya Git'e eklenmemelidir.
3. `MobilCuzdan_Vektor_Kaynakli.ico` dosyasını bu klasöre yerleştirin. Kaynak ICO, ChatGPT Library'de korunmuştur; kişisel e-posta içermeyen kaynak kodla birlikte bu depoya henüz ikili dosya olarak eklenemedi.
4. `MobilCuzdan_EXE_Olustur.bat` dosyasını çalıştırın.

BAT dosyası önce Thonny Python'unu, sonra PATH üzerindeki Python'u arar. Derleme geçici klasörde yapılır. Eski `build` ve `.spec` temizlenir; `dist` klasörüne dokunulmaz.

## Sürüm

`APP_VERSION = "3.7.1"` yalnızca Python kasa kaynağını işaretler. Android APK sürümü 3.7 olarak kalır.
