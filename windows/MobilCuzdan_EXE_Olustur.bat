@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "SOURCE=MobilCuzdan_Kasa_EXE_Hazir.txt"
set "ICON=MobilCuzdan_Vektor_Kaynakli.ico"
set "PYTHON_EXE="

if not exist "%SOURCE%" (
    echo HATA: %SOURCE% bulunamadi.
    pause
    exit /b 1
)

if not exist "%ICON%" (
    echo HATA: %ICON% bulunamadi.
    pause
    exit /b 1
)

for %%I in ("%SOURCE%") do set "SOURCE=%%~fI"
for %%I in ("%ICON%") do set "ICON=%%~fI"

if exist "%LOCALAPPDATA%\Programs\Thonny\python.exe" (
    set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Thonny\python.exe"
)

if not defined PYTHON_EXE (
    for /f "delims=" %%P in ('where python 2^>nul') do (
        if not defined PYTHON_EXE set "PYTHON_EXE=%%P"
    )
)

if not defined PYTHON_EXE (
    echo HATA: Python bulunamadi.
    pause
    exit /b 1
)

"%PYTHON_EXE%" --version
if errorlevel 1 goto hata

echo.
echo Gerekli paketler kuruluyor...
rem Release 3.7.4 certificate initialization fix.
rem Firebase SSL sertifika dosyalari EXE icine dahil edilir.
"%PYTHON_EXE%" -m pip install --upgrade pyinstaller requests pyserial certifi "qrcode[pil]" Pillow
if errorlevel 1 goto hata

echo.
echo TXT kaynak PY dosyasina kopyalaniyor...
copy /Y "%SOURCE%" "MobilCuzdan_Kasa_EXE_Hazir.py" >nul
if errorlevel 1 goto hata

echo.
echo EXE olusturuluyor...
echo Derleme ayni klasorde yapilacak. Gecici TEMP klasoru olusturulmayacak.

"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean --onefile --windowed --name "MobilCuzdan" --icon "%ICON%" --add-data "%ICON%;." --distpath "dist" --workpath "build" --specpath "." --collect-all certifi --collect-all requests --collect-all urllib3 --collect-all qrcode --hidden-import serial.tools.list_ports --hidden-import serial.tools.list_ports_windows "MobilCuzdan_Kasa_EXE_Hazir.py"

if errorlevel 1 goto hata
if not exist "dist\MobilCuzdan.exe" goto hata

echo.
echo EXE basariyla olusturuldu.
echo Gecici derleme dosyalari temizleniyor...

if exist "build" rmdir /s /q "build"
if exist "MobilCuzdan.spec" del /f /q "MobilCuzdan.spec"
if exist "MobilCuzdan_Kasa_EXE_Hazir.py" del /f /q "MobilCuzdan_Kasa_EXE_Hazir.py"

echo.
echo TAMAM: %CD%\dist\MobilCuzdan.exe
echo.
pause
exit /b 0

:hata
echo.
echo DERLEME BASARISIZ.
echo Mevcut dist klasoru silinmedi.
echo Gecici derleme dosyalari bu klasorde kaldi: %CD%
echo.
pause
exit /b 1