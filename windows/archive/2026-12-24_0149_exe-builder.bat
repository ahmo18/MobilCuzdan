@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

echo MobilCuzdan EXE hazirlaniyor...
echo.

if not exist "MobilCuzdan_Kasa_EXE_Hazir.txt" (
    echo HATA: MobilCuzdan_Kasa_EXE_Hazir.txt bulunamadi.
    pause
    exit /b 1
)
if not exist "MobilCuzdan.ico" (
    echo HATA: MobilCuzdan.ico bulunamadi.
    pause
    exit /b 1
)

where python >nul 2>nul
if errorlevel 1 (
    echo HATA: Python bulunamadi. Python PATH ayarini kontrol et.
    pause
    exit /b 1
)

echo Gerekli paketler kuruluyor...
python -m pip install --upgrade pyinstaller requests pyserial certifi "qrcode[pil]" Pillow
if errorlevel 1 goto hata

echo TXT kaynak gecici PY dosyasina kopyalaniyor...
copy /Y "MobilCuzdan_Kasa_EXE_Hazir.txt" "MobilCuzdan_Kasa_EXE_Hazir.py" >nul
if errorlevel 1 goto hata

echo EXE derleniyor...
python -m PyInstaller --noconfirm --clean --onefile --windowed --name "MobilCuzdan" --icon "MobilCuzdan.ico" --add-data "MobilCuzdan.ico;." --collect-all certifi --collect-all qrcode --hidden-import serial.tools.list_ports --hidden-import serial.tools.list_ports_windows "MobilCuzdan_Kasa_EXE_Hazir.py"
if errorlevel 1 goto hata

echo.
echo TAMAM. EXE dosyasi dist\MobilCuzdan.exe konumunda.
echo.
pause
exit /b 0

:hata
echo.
echo DERLEME BASARISIZ. Yukaridaki hata mesajini kontrol et.
echo.
pause
exit /b 1