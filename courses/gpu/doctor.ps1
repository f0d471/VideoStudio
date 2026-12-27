$ErrorActionPreference='Stop'
Push-Location "$PSScriptRoot/../.."
try {
  & ./tools/doctor.ps1
  $env:UV_CACHE_DIR="$pwd/.runtime/uv"
  $env:PYTHONPATH="$pwd/.runtime/lib"
  foreach($c in 'uv','pdfinfo','pdftotext','pdftoppm'){
    (Get-Command $c).Source
  }
  $py=uv python find 3.12
  if($LASTEXITCODE){throw 'Python 3.12'}
  & $py -B -c "import PIL,numpy,moderngl; print(PIL.__version__,numpy.__version__,moderngl.__version__); print(moderngl.create_standalone_context(require=430).info['GL_RENDERER'])"
  if($LASTEXITCODE){throw 'OpenGL or Python dependencies'}
  & $py -B tools/test_sdr709.py
  if($LASTEXITCODE){throw 'SDR'}
  node tools/roadmap.mjs courses/gpu
  if($LASTEXITCODE){throw 'roadmap'}
  & $py -B courses/gpu/references/check.py
  if($LASTEXITCODE){throw 'assets'}
  node --test --test-reporter=spec courses/gpu/tests/*.test.mjs courses/gpu/research/film02/film.test.mjs
  if($LASTEXITCODE){throw 'regression'}
} finally {Pop-Location}
