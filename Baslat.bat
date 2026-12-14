@echo off
setlocal

set "PROJECT_DIR=%~dp0"
set "PLAYER="
set "BLENDER="

if defined UPBGE_DIR (
    if exist "%UPBGE_DIR%\blenderplayer.exe" set "PLAYER=%UPBGE_DIR%\blenderplayer.exe"
    if exist "%UPBGE_DIR%\blender.exe" set "BLENDER=%UPBGE_DIR%\blender.exe"
)

if not defined PLAYER if exist "%PROJECT_DIR%UPBGE\blenderplayer.exe" set "PLAYER=%PROJECT_DIR%UPBGE\blenderplayer.exe"
if not defined BLENDER if exist "%PROJECT_DIR%UPBGE\blender.exe" set "BLENDER=%PROJECT_DIR%UPBGE\blender.exe"

set "TEMP_UPBGE=%LOCALAPPDATA%\Temp\upbge-0.50-extract\upbge-0.50-windows-x64"
if not defined PLAYER if exist "%TEMP_UPBGE%\blenderplayer.exe" set "PLAYER=%TEMP_UPBGE%\blenderplayer.exe"
if not defined BLENDER if exist "%TEMP_UPBGE%\blender.exe" set "BLENDER=%TEMP_UPBGE%\blender.exe"

if not defined PLAYER for %%E in (blenderplayer.exe) do if not "%%~$PATH:E"=="" set "PLAYER=%%~$PATH:E"
if not defined BLENDER for %%E in (blender.exe) do if not "%%~$PATH:E"=="" set "BLENDER=%%~$PATH:E"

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
echo UPBGE 0.50 klasorunu proje yanindaki UPBGE klasorune cikarin
echo veya UPBGE_DIR ortam degiskenini UPBGE klasorune ayarlayin.
pause
exit /b 1
