@echo off
rem Downloads the battle engine and game data from hideoutgacha.com into local\site (about 3.5 MB), with Windows
rem PowerShell alone: no Node.js needed. Run it once after downloading the project, and again when the site updates.
rem The files belong to hideoutgacha.com: everyone downloads their own copy. Don't share the local folder.
rem Extra data: get-site-files.cmd -Extra ruins,guild   (Wyrmbone Ruins floors 1801-2500, Guild Conquest boss)
cd /d "%~dp0"
powershell -NoProfile -ExecutionPolicy Bypass -File tools\fetch_site.ps1 %*
echo.
pause
