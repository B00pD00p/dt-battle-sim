@echo off
rem Runs the commands in experiments\overnight-plan.txt in order (lines starting with # are skipped).
rem Safe to stop and restart: finished battles are kept in results\ and skipped.
rem Battles run at low priority on two cores by default (user, 2026-12-18; one core 2026-12-15 to 12-18: the PC lagged on all but two).
rem   overnight.cmd              two cores (the default).
rem   overnight.cmd background   a quarter of the cores (at least 1).
rem   overnight.cmd full         all cores but two (fastest; for when you are away).
rem   set DT_WORKERS=3 before running it to pick the number yourself.
setlocal
cd /d "%~dp0"
if /i "%~1"=="background" if not defined DT_WORKERS set /a DT_WORKERS=%NUMBER_OF_PROCESSORS% / 4
if /i "%~1"=="full" set DT_FULL=1
if not defined DT_FULL if not defined DT_WORKERS set DT_WORKERS=2
rem DT_WORKERS is compared only when it is set: cmd fills in variables before it evaluates "if defined", so an
rem unset one on the same line is a syntax error that closes the window at once (2026-12-10).
if not defined DT_WORKERS goto workers_ok
if %DT_WORKERS% LSS 1 set DT_WORKERS=1
:workers_ok
if defined DT_WORKERS (echo Battle workers: %DT_WORKERS% of %NUMBER_OF_PROCESSORS% cores. Run "overnight.cmd full" to use all cores but two.) else (echo Battle workers: all cores but two.)
where node >nul 2>nul || (echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again. & pause & exit /b 1)
if not exist results mkdir results
rem Site check (user, 2026-12-16): says whether hideoutgacha has new game data (tools\check_site.ps1, results\site-check.txt).
rem It never stops the run; set DT_SKIP_SITECHECK=1 to skip it.
if not defined DT_SKIP_SITECHECK (
  echo === Site check
  powershell -NoProfile -ExecutionPolicy Bypass -File tools\check_site.ps1
  echo.
)
rem Self-test first (sim\selftest.mjs): team files legal for their server, engine deterministic, start-of-battle stats
rem equal to sim\selftest-snapshot.json, no equipped item inert, the practice dummy harmless. A failure stops the run
rem before any battle: a changed stat usually means a config or engine change that would make tonight's results
rem incomparable with earlier ones. set DT_SKIP_SELFTEST=1 to skip it.
if not defined DT_SKIP_SELFTEST (
  echo === Self-test, about 3 minutes
  node sim\selftest.mjs > results\selftest.txt 2>&1
  if errorlevel 1 goto selftest_failed
  type results\selftest.txt
)
goto plan
:selftest_failed
type results\selftest.txt
echo.
echo Self-test FAILED, see results\selftest.txt. No battles were run.
echo If a stat change is intended, run: node sim\selftest.mjs --update
echo If this copy of the project is out of date, update it from the repo first.
pause
exit /b 1
:plan
for /f "usebackq eol=# delims=" %%L in ("experiments\overnight-plan.txt") do (
  echo.
  echo === %%L
  cmd /c %%L
)
echo Done. Reports are the .txt files in the results folder.
pause
