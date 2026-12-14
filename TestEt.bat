@echo off
setlocal
chcp 65001 >nul
cd /d "%~dp0"

set "PYTHON=python"
where python >nul 2>nul
if errorlevel 1 set "PYTHON=py -3"

%PYTHON% --version
if errorlevel 1 (
    echo Python 3.10 or newer is required.
    pause
    exit /b 1
)

%PYTHON% -m py_compile kurallar.py oyun_bge.py create_scene.py test_demos.py test_calistir.py tests\test_kurallar.py
if errorlevel 1 goto failed

%PYTHON% test_calistir.py paket_ornek
if errorlevel 1 goto failed

%PYTHON% -m unittest discover -s tests -v
if errorlevel 1 goto failed

%PYTHON% test_demos.py
if errorlevel 1 goto failed

echo.
echo Tum derleme, test ve demo kontrolleri basarili.
pause
exit /b 0

:failed
echo.
echo Kontrol basarisiz. Yukaridaki hatayi inceleyin.
pause
exit /b 1
