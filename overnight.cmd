@echo off
rem Runs the commands in experiments\overnight-plan.txt in order (lines starting with # are skipped).
rem Safe to stop and restart: finished battles are kept in results\ and skipped.
rem Battles run at low priority.
rem   overnight.cmd        background mode: a quarter of the cores (at least 1), so you can keep working.
rem   overnight.cmd full   all cores but two, for when you are away.
rem   set DT_WORKERS=3 before running it picks the number yourself.
cd /d "%~dp0"
if /i "%~1"=="full" goto workers_set
if not defined DT_WORKERS set /a DT_WORKERS=%NUMBER_OF_PROCESSORS% / 4
if %DT_WORKERS% LSS 1 set DT_WORKERS=1
:workers_set
if defined DT_WORKERS (echo Background mode: %DT_WORKERS% battle workers of %NUMBER_OF_PROCESSORS% cores. Run "overnight.cmd full" when you are away.) else (echo Full mode: all cores but two.)
where node >nul 2>nul || (echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again. & pause & exit /b 1)
if not exist results mkdir results
for /f "usebackq eol=# delims=" %%L in ("experiments\overnight-plan.txt") do (
  echo.
  echo === %%L
  call %%L
)
echo Done. Reports are the .txt files in the results folder.
pause
