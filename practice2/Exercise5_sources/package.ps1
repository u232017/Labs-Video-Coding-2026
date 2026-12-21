param([Parameter(Mandatory)][string]$InputFolder)
$ErrorActionPreference = 'Stop'
$root = Join-Path $PSScriptRoot '../video_outputs/hls5'
$source = (Resolve-Path $InputFolder).Path
$inputs = @()
$maps = @()
$variants = @()
$i = 0
foreach ($level in '360p','480p','720p','1080p') {
    $file = Join-Path $source "$level.mp4"
    ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration -of csv=p=0 $file
    if ($LASTEXITCODE) { throw "Cannot read $file" }
    $inputs += @('-i', $file)
    $maps += @('-map', "${i}:v:0", '-map', "${i}:a:0")
    $variants += "v:$i,a:$i,name:$level"
    $i++
}
New-Item -ItemType Directory -Path "$root/stream20" -ErrorAction Stop | Out-Null
Push-Location "$root/stream20"
try {
    ffmpeg -nostdin -v error @inputs @maps -c copy -f hls -hls_time 2 -hls_playlist_type vod -hls_flags independent_segments -master_pl_name master.m3u8 -var_stream_map ($variants -join ' ') -hls_segment_filename '%v/seg%03d.ts' '%v/index.m3u8'
    if ($LASTEXITCODE) { throw 'HLS packaging failed' }
    Get-Content master.m3u8
} finally { Pop-Location }
