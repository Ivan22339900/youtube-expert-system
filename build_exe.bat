@echo off
rem Buduje plik wykonywalny (Windows). Wymaga: pip install -r requirements.txt pyinstaller
python -m pip install pyinstaller
pyinstaller --noconfirm --onefile --windowed --name YouTubeExpert ^
  --add-data "knowledge;knowledge" --add-data "resources;resources" ^
  --collect-all clips main.py
echo Gotowe: dist\YouTubeExpert.exe
