# Windows Kasa Uygulaması

Python kaynak sürümü: **3.7.1**. Bu, Windows kasa uygulamasının sürümüdür; Android APK sürümü 3.7 olarak kalır.

## İlk kurulum
1. `mobilcuzdan_config.example.json` dosyasını `mobilcuzdan_config.json` olarak kopyalayın.
2. Yerel `mobilcuzdan_config.json` içindeki `kasa_email` ve `bas_yonetici_email` alanlarını kendi Firebase hesaplarınızla doldurun. Gerçek dosya Git'e eklenmemelidir.
3. `MobilCuzdan_Vektor_Kaynakli.ico` bu klasörde bulunur ve EXE simgesi olarak kullanılır. Dosya silinirse BAT varsayılan uygulama simgesiyle devam eder.
4. `MobilCuzdan_EXE_Olustur.bat` dosyasını çalıştırın.

BAT önce Thonny Python'unu, sonra PATH üzerindeki Python'u arar. Gerekli paketleri kurar, derlemeyi geçici klasörde yapar ve yeni EXE başarıyla oluşmadan mevcut `dist/MobilCuzdan.exe` dosyasını değiştirmez. Başarılı derlemeden sonra geçici `build` ve `.spec` kalıntılarını temizler.

## Dosyalar
- `MobilCuzdan_Kasa_EXE_Hazir.txt`: tam Python kaynak kodu.
- `MobilCuzdan_EXE_Olustur.bat`: Windows EXE oluşturucu.
- `MobilCuzdan_vektorel.svg`: vektör simge kaynağı.
- `mobilcuzdan_config.example.json`: kişisel bilgi içermeyen ayar şablonu.
- `archive/`: tarihli, hassas değerleri maskelenmiş eski kaynak ve BAT sürümleri. Arşiv kopyaları yalnızca karşılaştırma içindir, doğrudan çalıştırılabilir kaynak değildir.

## Sürüm
`APP_VERSION = "3.7.1"` yalnızca Python kasa kaynağını işaretler. Android APK sürümü 3.7'dir.
