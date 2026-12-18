# Downloads the hideoutgacha.com battle-simulator files into local\site\ with Windows PowerShell alone (no Node.js).
# Same steps as tools/fetch_site.mjs; get-site-files.cmd runs this on a double-click.
#   powershell -NoProfile -ExecutionPolicy Bypass -File tools\fetch_site.ps1 [-Extra ruins,ruins-low,guild] [-Force]
# The files belong to hideoutgacha.com: everyone downloads their own copy, as the browser does when the simulator page
# opens. Never commit or share them.
param([string]$Extra = '', [switch]$Force, [string]$Base = 'https://www.hideoutgacha.com')
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'   # Windows PowerShell's progress bar slows downloads a lot
[Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12

$root = Split-Path -Parent $PSScriptRoot
$local = if ($env:DT_LOCAL) { $env:DT_LOCAL } else { Join-Path $root 'local' }
$site = Join-Path $local 'site'
$snapshot = Get-Content -Raw (Join-Path $PSScriptRoot 'site-snapshot.json') | ConvertFrom-Json
$Base = $Base.TrimEnd('/')
$ua = 'dt-battle-sim fetch_site (one-time setup download)'

function Fail($msg) { Write-Host ''; Write-Host "fetch_site: $msg" -ForegroundColor Red; exit 1 }
function GetText($url) {
  try { $c = (Invoke-WebRequest -UseBasicParsing -Uri $url -UserAgent $ua -TimeoutSec 90).Content }
  catch { Fail "could not get $url ($($_.Exception.Message)). Check the internet connection; a work or school network may block the site." }
  if ($c -is [byte[]]) { $c = [Text.Encoding]::UTF8.GetString($c) }   # Windows PowerShell returns bytes for some content types
  return $c
}
function GetFile($url, $name) {
  $tmp = Join-Path $site ".$name.part"
  try { Invoke-WebRequest -UseBasicParsing -Uri $url -UserAgent $ua -TimeoutSec 90 -OutFile $tmp }
  catch { Fail "could not get $url ($($_.Exception.Message))." }
  Move-Item -Force $tmp (Join-Path $site $name)
  return (Get-Item (Join-Path $site $name)).Length
}
function IsGzip($path) { $b = [IO.File]::ReadAllBytes($path); return ($b.Length -gt 2 -and $b[0] -eq 0x1f -and $b[1] -eq 0x8b) }

$range = { param($a, $b, $t) $a..$b | ForEach-Object { "$t.$_" } }
$extras = @{
  'ruins'     = @('stages', 'Copy.12', 'Copy.13', 'CopyEnemy.12', 'CopyEnemy.13', 'MonsterMyths.8', 'MonsterMyths.9', 'MonsterMyths.10') + (& $range 133 145 'Monsters')
  'ruins-low' = @('stages', 'Copy.10', 'Copy.11', 'CopyEnemy.0', 'CopyEnemy.10', 'CopyEnemy.11', 'MonsterMyths.0', 'MonsterMyths.5', 'MonsterMyths.6', 'MonsterMyths.7') + (& $range 12 14 'Monsters') + (& $range 112 132 'Monsters')
  'guild'     = @('Copy.4', 'Copy.5', 'CopyEnemy.4', 'Monsters.6')
}
$extraList = @($Extra.Split(',') | Where-Object { $_ })
foreach ($e in $extraList) { if (-not $extras.ContainsKey($e)) { Fail "unknown -Extra $e; known: ruins, ruins-low, guild" } }

$page = '/games/dragon-traveler/battle-simulator'
Write-Host "Reading $Base$page ..."
$html = GetText ($Base + $page)
$wp = [regex]::Match($html, '/_next/static/chunks/webpack-[0-9a-f]+\.js')
if (-not $wp.Success) { Fail 'the page lists no webpack runtime; the site layout changed. Get the files by hand (docs/data-sources.md).' }
$wpSrc = GetText ($Base + $wp.Value)
$m = [regex]::Match($wpSrc, '\b97801:"([0-9a-f]{8,})"')
if (-not $m.Success) { Fail 'chunk 97801 (the battle engine) is not in the webpack chunk map; the site was rebuilt. Get the files by hand (docs/data-sources.md) and tell the project owner.' }
$engineName = "97801.$($m.Groups[1].Value).js"

New-Item -ItemType Directory -Force $site | Out-Null
$have = @(Get-ChildItem -File $site | ForEach-Object { $_.Name })
$hasRuntime = @($have | Where-Object { $_ -match '^92619\..*\.js$' }).Count -gt 0
$upToDate = ($have -contains $engineName) -and ($have -contains 'core.json.gz') -and ($have -contains 'Copy.0.json.gz') -and $hasRuntime

if (-not ($upToDate -and -not $Force -and $extraList.Count -eq 0)) {
  # A different engine build: move every old site file aside so the simulator can't pick up a stale chunk or shard.
  $oldEngine = $have | Where-Object { $_ -match '^97801\..*\.js$' -and $_ -ne $engineName } | Select-Object -First 1
  $stale = @($have | Where-Object { -not $_.StartsWith('.') -and $_ -ne $engineName })
  if ($oldEngine -and $stale.Count) {
    $dir = Join-Path $local ("site-old-" + (Get-Date -Format 'yyyy-MM-dd') + "-" + $m.Groups[1].Value.Substring(0, 6))
    New-Item -ItemType Directory -Force $dir | Out-Null
    foreach ($n in $stale) { Move-Item -Force (Join-Path $site $n) (Join-Path $dir $n) }
    Write-Host "The site has a new engine build; the old files moved to $dir."
  }
  $enginePath = Join-Path $site $engineName
  if ($Force -or -not (Test-Path $enginePath)) {
    Write-Host "Downloading the battle engine $engineName ..."
    GetFile "$Base/_next/static/chunks/$engineName" $engineName | Out-Null
  }
  $engine = [IO.File]::ReadAllText($enginePath)
  if (-not ($engine.Contains('"Game.Table"') -and $engine.Contains('EnumProp'))) { Fail "$engineName doesn't look like the battle engine; the site changed. Tell the project owner." }
  $rt = [regex]::Match($engine, '"static/chunks/"\+[\w$]+\+"\.([0-9a-f]{8,})\.js"')
  if (-not $rt.Success -or -not $engine.Contains('92619')) { Fail 'the engine no longer names its runtime chunk 92619; the site changed. Tell the project owner.' }
  $dv = [regex]::Match($engine, '\{"r":"([0-9a-f]{8,})"\}')
  if (-not $dv.Success) { Fail 'the engine no longer names its data version; the site changed. Tell the project owner.' }
  $v = $dv.Groups[1].Value
  $want = @(@("92619.$($rt.Groups[1].Value).js", "/_next/static/chunks/92619.$($rt.Groups[1].Value).js", 'js'),
            @('core.json.gz', "/data/dt-sim/core.json.gz?v=$v", 'gz'),
            @('Copy.0.json.gz', "/data/dt-sim/Copy.0.json.gz?v=$v", 'gz'))
  $names = @($extraList | ForEach-Object { $extras[$_] }) | Select-Object -Unique
  foreach ($n in $names) { $want += , @("$n.json.gz", "/data/dt-sim/$n.json.gz?v=$v", 'gz') }
  foreach ($w in $want) {
    $p = Join-Path $site $w[0]
    if (-not $Force -and (Test-Path $p)) { continue }
    $len = GetFile ($Base + $w[1]) $w[0]
    if ($w[2] -eq 'gz' -and -not (IsGzip $p)) { Fail "$($w[0]) is not a gzip file (the site answered with something else)." }
    if ($w[2] -eq 'js' -and $len -lt 1000) { Fail "$($w[0]) is too small ($len bytes); the site answered with something else." }
    Write-Host ("  saved {0} ({1:N0} KB)" -f $w[0], ($len / 1024))
  }
} else {
  Write-Host "local\site already has the site's current engine ($engineName); nothing to download (-Force downloads again)."
}

$core = (Get-Item (Join-Path $site 'core.json.gz')).Length
Write-Host ''
Write-Host "Done: the site files are in $site"
if ($engineName -eq $snapshot.engine -and $core -eq $snapshot.coreBytes) {
  Write-Host "They match the snapshot the project's notes and results use (captured $($snapshot.captured))."
} else {
  Write-Host "NOTE: the site has newer files than the project's snapshot ($($snapshot.engine), core.json.gz $($snapshot.coreBytes) bytes, $($snapshot.captured))." -ForegroundColor Yellow
  Write-Host "Battles still run, but results can differ from the project's notes. Tell the project owner the site updated."
}
