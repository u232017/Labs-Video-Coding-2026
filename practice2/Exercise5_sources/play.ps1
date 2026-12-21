$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot '../video_outputs/hls5'
if (!(Test-Path "$root/stream20/master.m3u8")) { throw 'Run package.ps1 with the Exercise 4 MP4 folder first.' }
if (!(Test-Path "$root/node_modules/hls.js/dist/hls.min.js")) {
    npm.cmd install --prefix $root --no-audit --no-fund --ignore-scripts hls.js@1.6.13
    if ($LASTEXITCODE) { throw 'Could not install hls.js' }
}
Copy-Item -LiteralPath "$PSScriptRoot/player.html" -Destination "$root/index.html"
Write-Output 'Open http://127.0.0.1:8055/'
python -m http.server 8055 --bind 127.0.0.1 --directory $root
