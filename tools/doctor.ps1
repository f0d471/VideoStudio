$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot/.."
try {
  foreach($name in 'node','git','ffmpeg','ffprobe'){(Get-Command $name).Source}
  node --test --test-reporter=spec tools/*.test.mjs
  if($LASTEXITCODE){throw 'Core regression failed'}
  ffmpeg -hide_banner -encoders | Select-String 'h264_nvenc|libx264'
  if($LASTEXITCODE){throw 'FFmpeg unavailable'}
} finally {Pop-Location}
