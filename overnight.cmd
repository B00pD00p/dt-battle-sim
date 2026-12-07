@echo off
rem Runs the commands in experiments\overnight-plan.txt in order (lines starting with # are skipped).
rem Safe to stop and restart: finished battles are kept in results\ and skipped.
rem Battles run at low priority on all but two cores, so the PC stays usable.
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again. & pause & exit /b 1)
if not exist results mkdir results
for /f "usebackq eol=# delims=" %%L in ("experiments\overnight-plan.txt") do (
  echo.
  echo === %%L
  cmd /c %%L
)
echo Done. Reports are the .txt files in the results folder.
pause
