@echo off
rem Runs the standard batch: the meta league at three account tiers, then the impact tests for every team
rem (attacking and defending). Safe to stop and restart: finished battles are kept in results\ and skipped.
rem Battles run at low priority on all but two cores, so the PC stays usable.
cd /d "%~dp0"
where node >nul 2>nul || (echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again. & pause & exit /b 1)
if not exist results mkdir results
for %%T in (max high 30m) do (
  echo League, tier %%T
  node sim\league.mjs league teams --tier %%T --seeds 16 > results\league-%%T.txt
)
for %%F in (teams\*.json) do (
  echo Impact, %%~nF attacking
  node sim\league.mjs impact %%F --tier max --seeds 4 > results\impact-%%~nF-att-max.txt
  echo Impact, %%~nF defending
  node sim\league.mjs impact %%F --tier max --seeds 4 --defense > results\impact-%%~nF-def-max.txt
)
echo Done. Reports are the .txt files in the results folder.
pause
