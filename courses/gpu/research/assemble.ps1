$ErrorActionPreference='Stop'
$PSNativeCommandUseErrorActionPreference=$true
if(!(Test-Path 'courses/gpu/research/art01')){throw '请在仓库根目录运行'}
$root=Join-Path (Split-Path (Get-Location).Path) 'Raw/AI_Infra/GPU_Architecture'
$pd=(Get-Command pdftoppm).Source
New-Item -ItemType Directory -Force out/gpu/research/round1/refs | Out-Null
$idx=0
foreach($item in @('02_nvidia_cuda_docs/CUDA_C_Best*pdf:44','02_nvidia_cuda_docs/CUDA_C_Best*pdf:47','02_nvidia_cuda_docs/CUDA_C_Best*pdf:52','04_university_lectures/Caltech*pdf:13','01_nvidia_whitepapers/*GA100*pdf:20','06_course_references/rdna*pdf:17','06_course_references/Flash*pdf:2','06_course_references/Flash*pdf:6','03_papers_and_patents/*Roofline*pdf:8')){
 $f,$page=$item.Split(':')
 $idx++;$p=(Get-Item "$root/$f").FullName
 & $pd -singlefile -f $page -l $page -scale-to 1400 -jpeg $p "out/gpu/research/round1/refs/$idx"
}

node courses/gpu/research/review.mjs
Push-Location out/gpu/research/round1
try {
foreach($m in 'print','clay','plan'){
 ffmpeg -loglevel error -y -i "$m.mp4" -vf "select='eq(n,48)+eq(n,121)+eq(n,207)+eq(n,336)+eq(n,460)',scale=384:216,tile=5x1" -frames:v 1 "$m.jpg"
}
ffmpeg -loglevel error -y -i clay.jpg -i print.jpg -i plan.jpg -filter_complex "vstack=3" -frames:v 1 -q:v 2 board.jpg
ffmpeg -v error -y -i access.mp4 -vf "select='eq(n,120)+eq(n,356)+eq(n,480)+eq(n,701)',scale=640:360,tile=2x2" -frames:v 1 access.jpg
ffmpeg -loglevel error -y -i print.mp4 -i access.mp4 -filter_complex "[0:v][1:v]concat=n=2:v=1:a=0" -c:v h264_nvenc -cq 14 -b:v 0 -movflags faststart review.mp4
} finally {Pop-Location}
