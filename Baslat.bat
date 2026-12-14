@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "PLAYER="
set "BLENDER="
set "INSTALLED_UPBGE=%LOCALAPPDATA%\Programs\UPBGE\0.50-c59198cbe361\upbge-0.50-windows-x64"

if defined UPBGE_DIR (
    if exist "%UPBGE_DIR%\blenderplayer.exe" set "PLAYER=%UPBGE_DIR%\blenderplayer.exe"
    if exist "%UPBGE_DIR%\blender.exe" set "BLENDER=%UPBGE_DIR%\blender.exe"
)

if not defined PLAYER if exist "%PROJECT_DIR%UPBGE\blenderplayer.exe" set "PLAYER=%PROJECT_DIR%UPBGE\blenderplayer.exe"
if not defined BLENDER if exist "%PROJECT_DIR%UPBGE\blender.exe" set "BLENDER=%PROJECT_DIR%UPBGE\blender.exe"

set "TEMP_UPBGE=%LOCALAPPDATA%\Temp\upbge-0.50-extract\upbge-0.50-windows-x64"
if not defined PLAYER if exist "%TEMP_UPBGE%\blenderplayer.exe" set "PLAYER=%TEMP_UPBGE%\blenderplayer.exe"
if not defined BLENDER if exist "%TEMP_UPBGE%\blender.exe" set "BLENDER=%TEMP_UPBGE%\blender.exe"

if not defined PLAYER if exist "%INSTALLED_UPBGE%\blenderplayer.exe" set "PLAYER=%INSTALLED_UPBGE%\blenderplayer.exe"
if not defined BLENDER if exist "%INSTALLED_UPBGE%\blender.exe" set "BLENDER=%INSTALLED_UPBGE%\blender.exe"

if not defined PLAYER if not defined BLENDER (
    echo UPBGE 0.50 bulunamadi. Ilk kullanimda yaklasik 280 MB indirilecek.
    powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%PROJECT_DIR%Kurulum.ps1"
    if errorlevel 1 (
        echo Kurulum basarisiz. Internet baglantisini ve PowerShell hata mesajini kontrol edin.
        pause
        exit /b 1
    )
    if exist "%INSTALLED_UPBGE%\blenderplayer.exe" set "PLAYER=%INSTALLED_UPBGE%\blenderplayer.exe"
    if exist "%INSTALLED_UPBGE%\blender.exe" set "BLENDER=%INSTALLED_UPBGE%\blender.exe"
)

if defined PLAYER (
    start "" "%PLAYER%" "%PROJECT_DIR%oyun.blend"
    exit /b 0
)

if defined BLENDER (
    start "" "%BLENDER%" "%PROJECT_DIR%oyun.blend"
    echo Oyun sahnesi acildi. Oyun penceresini baslatmak icin UPBGE'de P tusuna basin.
    exit /b 0
)

echo UPBGE 0.50 bulunamadi.
echo UPBGE kurulumu tamamlanmadi. PowerShell hata mesajini yukarida kontrol edin.
pause
exit /b 1
