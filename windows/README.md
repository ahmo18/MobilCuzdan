# Windows Kasa Uygulaması

Python kaynak sürümü: **3.7.1**. Bu, Windows kasa uygulamasının sürümüdür; Android APK sürümü 3.7 olarak kalır.

## İlk kurulum
1. `MobilCuzdan_EXE_Olustur.bat` dosyasını çalıştırın.
2. Evet. Bu kadar. Kurulum bittiğinde 2 kez herhangi bir tuşa basmak, kurucuyu kapatmak için yeterli olacaktır.

BAT uzantılı kurucu için bilgisayarınızda hazır gelen Python gereklidir. Başarılı derlemeden sonra geçici `build` ve `.spec` kalıntılarını temizler.

## Dosyalar
- `MobilCuzdan_Kasa_EXE_Hazir.txt`: Kurucunun kaynağı.
- `MobilCuzdan_EXE_Olustur.bat`: Kurucu.
- `MobilCuzdan_vektorel.svg`: Uygulamanın simgesini önizler. Silinmemesi gerekir.

## Sürüm
`APP_VERSION = "3.7.1"` yalnızca Python kasa kaynağını işaretler. Android APK sürümü 3.7'dir.

Kurucu işini bitirdikten sonra `dist` klasöründe oluşan programı yeniden adlandırıp istediğiniz şekilde kullanabilirsiniz.
