@echo off
REM Build-Skript fuer GameTextbox.exe
REM Erzeugt eine Single-File .exe mit PyInstaller

cd /d "%~dp0"

echo.
echo === Raeume alten Build auf ===
if exist "build" rmdir /s /q "build"
if exist "dist" rmdir /s /q "dist"
if exist "GameTextbox.spec" del "GameTextbox.spec"

echo.
echo === Baue GameTextbox.exe ===
pyinstaller ^
    --name "GameTextbox" ^
    --onefile ^
    --windowed ^
    --collect-all customtkinter ^
    --add-data "presets.py;." ^
    --add-data "gametextbox.py;." ^
    --hidden-import PIL._tkinter_finder ^
    gui.py

if errorlevel 1 (
    echo.
    echo !! Build FEHLGESCHLAGEN !!
    exit /b 1
)

echo.
echo === Fertig ===
echo Die .exe liegt in: dist\GameTextbox.exe
