param([ValidateSet('NTSC', 'PAL', 'PAL60', 'PALN', 'SECAM')][string]$Tv = 'NTSC', [switch]$Run, [switch]$Test)
$ErrorActionPreference = 'Stop'
$root     = $PSScriptRoot
$dasm     = 'dasm'
$emulator = ''
$python   = 'python'
$local    = Join-Path $root 'build.local.ps1'
if (Test-Path $local) { . $local }
if ($env:DASM)     { $dasm = $env:DASM }
if ($env:EMULATOR) { $emulator = $env:EMULATOR }
if ($env:PYTHON)   { $python = $env:PYTHON }
if (-not (Get-Command $dasm -ErrorAction SilentlyContinue)) {
    throw "DASM not found: put dasm on the PATH, set `$env:DASM or set `$dasm in build.local.ps1"
}
if ($Run -and -not $emulator) {
    throw "No emulator set: put the path of your Atari 2600 emulator in `$env:EMULATOR or in `$emulator in build.local.ps1"
}
$Tv   = $Tv.ToUpper()
$out  = Join-Path $root 'build'
$gen  = if ($Tv -eq 'NTSC') { Join-Path $out 'gen' } else { Join-Path $out ('gen-' + $Tv.ToLower()) }
$name = if ($Tv -eq 'NTSC') { 'aladu' } else { 'aladu-' + $Tv.ToLower() }
New-Item -ItemType Directory -Force $gen | Out-Null

& $python (Join-Path $root 'tools\gen_assets.py') F800 $Tv
if ($LASTEXITCODE) { throw 'gen_assets failed' }

& $dasm (Join-Path $root 'src\aladu.asm') -f3 "-I$root\src" "-I$gen" `
    "-o$out\$name.bin" "-s$out\$name.sym" "-l$out\$name.lst"
if ($LASTEXITCODE) { throw 'dasm failed' }
$size = (Get-Item "$out\$name.bin").Length
if ($size -ne 32768) { throw "ROM has $size bytes (expected 32768)" }
Write-Host "OK: build\$name.bin ($size bytes, $Tv)"

if ($Test) { & $python (Join-Path $root 'tools\vcsim.py') "$out\$name.bin" --frames 120 --snap 60,120 --out "$out\test-$($Tv.ToLower())" }
if ($Run)  { & $emulator "$out\$name.bin" }
