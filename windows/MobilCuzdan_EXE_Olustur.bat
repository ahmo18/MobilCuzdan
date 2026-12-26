@echo off
chcp 65001 >nul
setlocal
cd /d "%~dp0"

set "ICON=MobilCuzdan_Vektor_Kaynakli.ico"
set "SOURCE=MobilCuzdan_Kasa_EXE_Hazir.txt"
set "PYTHON_EXE="

REM Dosya yollarini mutlak hale getir. PyInstaller gecici klasorde calisacak.
if not exist "%SOURCE%" (
    echo HATA: %SOURCE% bulunamadi.
    pause
    exit /b 1
)
set "ICON_ARGS="
if exist "%ICON%" (
    for %%I in ("%ICON%") do set "ICON=%%~fI"
) else (
    echo UYARI: Harici ICO bulunamadi. EXE varsayilan simgeyle derlenecek.
    set "ICON="
)
REM ICO yalnizca EXE simgesi olarak kullaniliyor; uygulama calisirken dosyaya ihtiyac duymuyor.
REM Bu nedenle --add-data kullanilmiyor.
if defined ICON set ICON_ARGS=--icon "%ICON%"
for %%S in ("%SOURCE%") do set "SOURCE=%%~fS"

echo MobilCuzdan EXE hazirlaniyor...
echo ICO: "%ICON%"
echo Kaynak: "%SOURCE%"
echo.

REM Once Thonny Python'unu, sonra PATH uzerindeki Python'u dene.
if exist "%LOCALAPPDATA%\Programs\Thonny\python.exe" set "PYTHON_EXE=%LOCALAPPDATA%\Programs\Thonny\python.exe"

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
if errorlevel 1 (
    echo HATA: Python calistirilamadi: "%PYTHON_EXE%"
    pause
    exit /b 1
)

set "STAGE=%TEMP%\MobilCuzdan_Build_%RANDOM%_%RANDOM%"
mkdir "%STAGE%\dist" 2>nul
mkdir "%STAGE%\build" 2>nul
if errorlevel 1 goto hata

echo.
echo Kullanilan Python: "%PYTHON_EXE%"
echo Gerekli paketler kuruluyor...
"%PYTHON_EXE%" -m pip install --upgrade pyinstaller requests pyserial certifi "qrcode[pil]" Pillow
if errorlevel 1 goto hata

echo.
echo TXT kaynak gecici PY dosyasina kopyalaniyor...
copy /Y "%SOURCE%" "MobilCuzdan_Kasa_EXE_Hazir.py" >nul
if errorlevel 1 goto hata

echo.
echo EXE gecici klasorde olusturuluyor...
"%PYTHON_EXE%" -m PyInstaller --noconfirm --clean --onefile --windowed --name "MobilCuzdan" --distpath "%STAGE%\dist" --workpath "%STAGE%\build" --specpath "%STAGE%" %ICON_ARGS% --collect-all certifi --collect-all qrcode --hidden-import serial.tools.list_ports --hidden-import serial.tools.list_ports_windows "MobilCuzdan_Kasa_EXE_Hazir.py"
if errorlevel 1 goto hata

if not exist "%STAGE%\dist\MobilCuzdan.exe" (
    echo HATA: PyInstaller tamamlandi ancak EXE bulunamadi.
    goto hata
)

echo.
echo Yeni EXE dogrulandi. dist klasorune aktariliyor...
if not exist "dist" mkdir "dist"
copy /Y "%STAGE%\dist\MobilCuzdan.exe" "dist\MobilCuzdan.exe" >nul
if errorlevel 1 goto hata

if not exist "dist\MobilCuzdan.exe" (
    echo HATA: EXE dist klasorune aktarilamadi.
    goto hata
)

echo.
echo Yeni EXE hazir. Eski derleme dosyalari simdi temizleniyor...
set "CLEANER=%TEMP%\MobilCuzdan_Temizlik_%RANDOM%_%RANDOM%.bat"

(
    echo @echo off
    echo chcp 65001 ^>nul
    echo cd /d "%~dp0"
    echo echo Eski derleme dosyalari temizleniyor...
    echo if exist "build" rmdir /s /q "build"
    echo if exist "MobilCuzdan.spec" del /f /q "MobilCuzdan.spec"
    echo echo Temizlik tamamlandi. dist klasorune dokunulmadi.
    echo pause
) > "%CLEANER%"

REM Yonetici izni gerekmiyor. Temizlik icin ayri normal CMD ac ve bitmesini bekle.
start "MobilCuzdan Temizlik" /wait "%ComSpec%" /c ""%CLEANER%""
set "CLEAN_RESULT=%ERRORLEVEL%"
del /q "%CLEANER%" >nul 2>nul

if not "%CLEAN_RESULT%"=="0" (
    echo UYARI: Temizlik CMD'si hata koduyla kapandi.
    echo EXE yine de basariyla olusturuldu.
)

rmdir /s /q "%STAGE%" >nul 2>nul
del /q "MobilCuzdan_Kasa_EXE_Hazir.py" >nul 2>nul

echo.
echo TAMAM. EXE olusturuldu:
echo %CD%\dist\MobilCuzdan.exe
echo Eski EXE, yeni derleme basarili olmadan degistirilmedi.
echo.
pause
exit /b 0

:hata
echo.
echo DERLEME BASARISIZ. Eski dist\MobilCuzdan.exe korunmustur.
echo Gecici derleme klasoru: %STAGE%
echo.
pause
exit /b 1