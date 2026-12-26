$ErrorActionPreference='Stop'
$folder=if($env:GPU_RAW){$env:GPU_RAW}else{Join-Path $PSScriptRoot '../../../../Raw/AI_Infra/GPU_Architecture'}
$lib=Get-Content "$PSScriptRoot/library.json" -Raw | ConvertFrom-Json -AsHashtable
foreach($line in Get-Content "$PSScriptRoot/public.tsv"){
  $name,$url,$title=$line -split "`t"
  $entry=$lib[$name]
  if (!$entry -or $entry.url -cne $url -or $url -notmatch '^https://' -or
      $entry.path -notmatch '^0[37]_[a-zA-Z_]+/[a-zA-Z0-9_-]+\.(pdf|html|cu|py)$'){throw $name}
  $file=Join-Path $folder $entry.path
  if(Test-Path -LiteralPath $file){
    if((Get-FileHash -LiteralPath $file).Hash -ne $entry.sha256){throw "Changed file $name"}
    continue
  }
  New-Item -ItemType Directory -Force (Split-Path $file) | Out-Null
  curl.exe --proto '=https' -fsSL --max-time 100 --retry 1 $url -o "$file.part"
  if ($LASTEXITCODE -or (Get-FileHash -LiteralPath "$file.part").Hash -ne $entry.sha256){throw "Source changed or unavailable $name"}
  Move-Item -LiteralPath "$file.part" -Destination $file
}
'Public sources verified'
