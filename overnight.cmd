@echo off
rem Runs the commands in experiments\overnight-plan.txt in order (lines starting with # are skipped).
rem Safe to stop and restart: finished battles are kept in results\ and skipped.
rem Battles run at low priority on all but two cores, so the PC stays usable.
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again. & pause & exit /b 1)
if not exist results mkdir results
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
