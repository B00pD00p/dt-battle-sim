@echo off
rem Plays one team file against a field of meta teams (both attacking and defending) and prints the result.
rem   Double-click it, or from a terminal:  run.cmd my-teams\my-team.json [global or tw] [seeds] [cores]
rem First run: downloads the site's battle engine and game data into local\site (tools\fetch_site.mjs).
rem Results go to results\my-<team>.jsonl; running the same team again skips battles that already finished.
rem Runs light by default: one core at low priority, so the PC stays usable. A 4th argument sets the number of
rem cores (run.cmd my-teams\my-team.json global 8 4); more is faster but the PC may lag. set DT_WORKERS=N works too.
setlocal
cd /d "%~dp0"
where node >nul 2>nul || goto no_node
if not exist results mkdir results

if exist local\site\core.json.gz goto have_site
echo === First run: downloading the battle engine and game data from hideoutgacha.com
node tools\fetch_site.mjs
if errorlevel 1 goto failed
:have_site

set "TEAM=%~1"
if not "%TEAM%"=="" goto have_team
echo.
echo Team files in my-teams:
dir /b my-teams\*.json
echo.
set /p "TEAM=Team file [my-teams\example-team.json]: "
if "%TEAM%"=="" set "TEAM=my-teams\example-team.json"
:have_team
if exist "%TEAM%" goto team_ok
if exist "my-teams\%TEAM%" set "TEAM=my-teams\%TEAM%"
if exist "my-teams\%TEAM%.json" set "TEAM=my-teams\%TEAM%.json"
if not exist "%TEAM%" goto no_team
:team_ok
for %%F in ("%TEAM%") do set "NAME=%%~nF"

set "FIELDCHOICE=%~2"
if not "%FIELDCHOICE%"=="" goto have_field
set /p "FIELDCHOICE=Opponents: global or tw [global]: "
:have_field
if "%FIELDCHOICE%"=="" set "FIELDCHOICE=global"
set "FIELD=teams-global"
if /i "%FIELDCHOICE%"=="tw" set "FIELD=teams-tw-field"
if /i "%FIELDCHOICE%"=="2" set "FIELD=teams-tw-field"

set "SEEDS=%~3"
if "%SEEDS%"=="" set "SEEDS=8"
if not "%~4"=="" set "DT_WORKERS=%~4"
if not defined DT_WORKERS set "DT_WORKERS=1"

echo.
echo === Quick self-test (about 30 seconds)
node sim\selftest.mjs --quick > results\selftest-quick.txt 2>&1
if errorlevel 1 goto selftest_failed

echo.
echo === %TEAM% vs %FIELD%, 30M accounts, %SEEDS% seeds per matchup, attacking and defending
echo Using %DT_WORKERS% of %NUMBER_OF_PROCESSORS% cores. Faster: add the number of cores at the end, e.g. run.cmd "%TEAM%" %FIELDCHOICE% %SEEDS% 4 (the PC may lag).
node sim\league.mjs compare "%TEAM%" --field %FIELD% --tier 30m --seeds %SEEDS% --out "results\my-%NAME%-%FIELD%.jsonl"
if errorlevel 1 goto failed
echo.
echo How to read it: "win %%" is over every battle; "att win %%" attacking (you must wipe them), "def hold %%" defending.
echo "own HP margin" and the opponent columns run from -1 to +1: your team's HP left minus theirs at the end.
echo Results: results\my-%NAME%-%FIELD%.jsonl. Run again with more seeds (run.cmd %TEAM% %FIELDCHOICE% 16) for firmer numbers.
pause
exit /b 0

:no_node
echo Node.js is not installed. Install the LTS version from https://nodejs.org and run this again.
pause
exit /b 1
:no_team
echo Team file "%TEAM%" not found. Copy my-teams\example-team.json, edit it, and give its name.
pause
exit /b 1
:selftest_failed
type results\selftest-quick.txt
echo.
echo The self-test failed (report above, also in results\selftest-quick.txt). If it mentions changed stats right after
echo the site updated, the project hasn't caught up with the new data yet: tell the project owner.
pause
exit /b 1
:failed
echo.
echo Something went wrong (see above).
pause
exit /b 1
