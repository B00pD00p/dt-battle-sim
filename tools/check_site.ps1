# Checks whether hideoutgacha has replaced its game data since the snapshot this project runs on
# (docs/data-sources.md, "Snapshot used for the notes"). Called by overnight.cmd before the self-test; never stops the run.
# After new site data is taken in, set $knownBytes / $knownDate to the new core.json.gz (user, 2026-12-16).
$knownBytes = 1229376
$knownDate  = [datetime]::Parse('2026-12-11T17:25:00Z').ToUniversalTime()
$url = 'https://www.hideoutgacha.com/data/dt-sim/core.json.gz'
$out = Join-Path $PSScriptRoot '..\results\site-check.txt'
try {
  $r = Invoke-WebRequest -UseBasicParsing -Method Head -Uri $url -TimeoutSec 20
  $len = $r.Headers['Content-Length'] | Select-Object -First 1
  $lm  = $r.Headers['Last-Modified']  | Select-Object -First 1
  $mod = $null
  if ($lm) { $mod = [datetime]::Parse($lm).ToUniversalTime() }
  $sizeChanged = $len -and ([int64]$len -ne $knownBytes)
  $dateChanged = $mod -and ([math]::Abs(($mod - $knownDate).TotalHours) -gt 1)
  $now = "core.json.gz now: $len bytes, modified $lm (ours: $knownBytes bytes, modified 2026-12-11 17:25 UTC)"
  if ($sizeChanged -or $dateChanged) {
    $msg = "SITE DATA UPDATED on hideoutgacha. $now`r`nTell Claude: new site data to take in (docs/data-sources.md, 'When the site updates'; Lord is on the to-do list)."
  } else {
    $msg = "Site data unchanged. $now"
  }
} catch {
  $msg = "Site check skipped: could not reach hideoutgacha ($($_.Exception.Message))."
}
$msg | Tee-Object -FilePath $out
