param(
 [ValidateSet("baseline","stage","list","matrix","final","pc","python","focus")] [string]$Suite="stage",
 [ValidateSet("00","01","10","11")] [string]$Flags="00",
 [ValidateSet("intent","dialogue","evidence","teaching")] [string]$Slice="intent",
 [string[]]$Cases=@(),
 [guid]$RunId=[guid]::NewGuid()
)
$matrixCases=@("actions13.spec","course13.spec","memory13.spec","journey13.spec","windows14.spec","memory14.spec","inspect14.spec","fl-main35.spec","coach12.spec","evidence12.spec","windows15.spec","journeys15.spec",
 "intent151.spec","dialogue151.spec","fallback151.spec","evidence151.spec","teaching151.spec")
$focus=@{
 intent=@("intent151.spec","windows15.spec")
 dialogue=@("journeys15.spec","dialogue151.spec","fallback151.spec")
 evidence=@("inspect14.spec","evidence151.spec")
 teaching=@("teaching151.spec","memory14.spec")
}
$selection=$Cases.Length -gt 0
if($selection -and $Suite -in "pc","final","matrix"){throw "Full coverage cannot be filtered"}
if(!$selection){$Cases=if($Suite -eq "focus"){$focus[$Slice]}else{$matrixCases}}
if($Suite -eq "final" -and $Flags -ne "00"){throw "Final uses the 00 baseline"}
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONUTF8="1"
$env:DAW_RUN=Join-Path $PWD ".local-grading/v151/$RunId"
$again=Test-Path $env:DAW_RUN
if(!$again){New-Item -ItemType Directory $env:DAW_RUN | Out-Null}
$stamp=Join-Path $env:DAW_RUN "inputs.sha256"
$env:DAW_LESSON14="0"
$env:PC_WORKERS="1"
$env:DAW_KB=Join-Path $env:DAW_RUN "kb"
$env:DAW_LIBRARY=Join-Path $env:DAW_RUN "db.sqlite3"
$env:DAW_DISABLE_LOCAL_MODEL="1"
$env:DAW_RETRIEVAL="fts"
$env:DAW_GRAPH12=$Flags.Substring(0,1)
$env:DAW_AGENT12=$Flags.Substring(1,1)
$env:DAW_LESSON13="0"
$env:DAW_OPEN_BROWSER="0"
$env:OMP_NUM_THREADS="1"
$env:OPENBLAS_NUM_THREADS="1"
Remove-Item Env:GEMINI_API_KEY,Env:GOOGLE_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13,Env:DAW_LIVE14,Env:DAW_LIVE15 -ErrorAction SilentlyContinue
$py=".\.venv\Scripts\python.exe"
$npm="npm.cmd"
Remove-Item Env:DAW_PC_TIMING,Env:DAW_PC_INDEX,Env:DAW_TEST_ROOT -ErrorAction SilentlyContinue
$head=(& git rev-parse HEAD)
if($LASTEXITCODE){throw "Missing HEAD"}
$tree=(& $py -m tools.inputs151)
if($LASTEXITCODE -or !$tree){throw "Cannot fingerprint checkout"}
$inputs=@($Suite,$Slice,$Flags,$selection,($Cases -join ","),$head,$tree,(& node --version),(& npm.cmd --version),$env:CI,$env:DAW_RETRIEVAL,$env:PC_WORKERS,$env:PYTEST_ADDOPTS)
$hash=[BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($inputs -join "`n")))
if($again){
 if((Get-Content -LiteralPath $stamp -Raw).Trim() -ne $hash){throw "Inputs changed. Start a new run."}
}else{Set-Content -LiteralPath $stamp -Value $hash}
$script:failures=0
$script:buildId="prebuild"
Set-Content "$env:DAW_RUN/revision" "$head $tree"
function Get-DawProof([string]$prefix) {
 $files=@("$prefix.out","$prefix.err")
 if($prefix -match '[\\/]edge(-[01]{2})?$'){$files+="$prefix.time"}
 foreach($f in $files){if(!(Test-Path -LiteralPath $f -PathType Leaf)){return "incomplete"}}
 return ($files|ForEach-Object {(Get-FileHash -LiteralPath $_).Hash}) -join "-"
}
$env:DAW_RUN
function Invoke-DawCheck([string]$Step,[string]$Program,[string[]]$Arguments) {
 $prefix=Join-Path $env:DAW_RUN $Step
 $script:success=$false
 $marker="$prefix.done"
 if($again -and $Step -notin "build","index" -and $Step -notlike "ids*" -and (Test-Path $marker) -and (Test-Path "$prefix.out") -and (Test-Path "$prefix.err")){
  $previous=(Get-Content $marker -Raw).Trim()
  if((Get-DawProof $prefix) -ne "incomplete" -and $previous -eq "$hash $(Get-DawProof $prefix) $script:buildId"){
   $script:success=$true
   Write-Output "$Step resumed"
   return
  }
 }
 Set-Content $marker "pending"
 if($Step -like "edge*"){
  $env:DAW_PC_TIMING="$prefix.time"
  [IO.File]::WriteAllText($env:DAW_PC_TIMING,"")
 }else{Remove-Item Env:DAW_PC_TIMING -ErrorAction SilentlyContinue}
 $timer=[Diagnostics.Stopwatch]::StartNew()
 $ErrorActionPreference="Continue"
 & $Program @Arguments 1> "$prefix.out" 2> "$prefix.err"
 $code=$LASTEXITCODE
 $timer.Stop()
 $ErrorActionPreference="Stop"
 foreach($file in "$prefix.out","$prefix.err"){
  $s=Get-Content -LiteralPath $file -Raw
  if($s){
   # An uncaught ASGI callback can escape even when all page assertions pass.
   if($s -match "Exception in callback|UnhandledPromiseRejection|Fatal Python error" -or
     ($file -eq "$prefix.err" -and $s -match "Traceback [(]most recent call last[)]")){
    $code=1
   }
   $s=$s.Replace($PWD.Path,"<repo>").Replace($env:USERPROFILE,"<home>") -replace 'AIza[\w-]{35}|(?i:x-goog-api-key|authorization|GEMINI_API_KEY)[^\r\n]*','[redacted]'
   Set-Content -LiteralPath $file -Value $s -Encoding UTF8
  }
 }
 if($Step -like "edge*" -and $code -eq 0){
  $rows=Get-Content "$prefix.time" | ForEach-Object {ConvertFrom-Json $_}
  $runs=@($rows|Where-Object {$_.spec})
  if(!$runs.Length -or ($runs|Where-Object {$_.retry -or $_.status -ne "passed"}) -or
       ($runs|Group-Object id|Where-Object {$_.Count -ne 1})){ $code=1 }
 }
 if($code -eq 0 -and ($Step -eq "python" -or $Step -like "edge*" -or $Step -in "list","selection")){
  $log=Get-Content "$prefix.out" -Raw
  if($Step -in "list","selection"){
   if($log -notmatch 'Total: [1-9]\d* tests? in '){ $code=1 }
  }elseif($log -notmatch '[1-9]\d* passed' -or $log -match '(?m)^\s*[1-9]\d* (skipped|flaky|failed|did not run|interrupted)'){
   $code=1
  }
 }
 $result=[ordered]@{step=$Step;exit=$code;seconds=$timer.Elapsed.TotalSeconds;args=$Arguments;flags=$Flags}
 $json=ConvertTo-Json -InputObject $result -Compress
 Add-Content -Path "$env:DAW_RUN/status.jsonl" -Value $json -Encoding UTF8
 "$Step $code $($timer.Elapsed.TotalSeconds)"
 if($code -ne 0){$script:failures++}
 else{
  $script:success=$true
  Set-Content $marker "$hash $(Get-DawProof $prefix) $script:buildId"
 }
}
$pc=@("--prefix","frontend","run","test:e2e:pc","--","--workers=1")
if($Suite -in "final","list","pc"){
 $listing=$pc+@("--list")
 if($Suite -eq "list" -and $selection){$listing+=$Cases}
 Invoke-DawCheck "list" $npm $listing
}
if($Suite -notin "list","pc","matrix"){
 $tests=@("tests/test_review120.py","tests/test_review130.py","tests/test_review140.py")
 if($Suite -eq "final"){$tests=@()}
 elseif($Suite -eq "focus"){
  $names=switch($Slice){
   "intent" {"review150","intent15","intent151","packets15","transfer15","remedy13","guidance151"}
   "dialogue" {"teacher15","packets15","receipts15","dialogue151","reteach151"}
   "evidence" {"review150","gain15","focus15","teacher15","evidence151","scope151","guidance151"}
   "teaching" {"memory13","memory14","panel13","panel14","teaching151"}
  }
  $tests=@($names|ForEach-Object {"tests/test_$_.py"})
  $extra=switch($Slice){
   "intent" {"draft","targets","split","length"}
   "dialogue" {"written_follow"}
   "evidence" {"gain_scope","trap_feedback"}
   "teaching" {"trap_feedback"}
  }
  $tests+=@($extra|ForEach-Object {"tests/test_overnight151.py::test_night_$_"})
 }elseif($Suite -ne "baseline"){
  $tests+="tests/test_review150.py"
  $tests+=@(Get-ChildItem tests/test_*.py | Where-Object {$_.BaseName -match "(?:13|14|15|151)$"} | ForEach-Object {"tests/"+$_.Name})
  $tests=@($tests|Sort-Object -Unique)
 }
 Invoke-DawCheck "python" $py (@("-m","pytest","-v","--tb=short")+$tests)
}
if($Suite -notin "python","list"){
 # npm build already includes tsc --noEmit. Keep the separate check if that changes.
 if((Get-Content frontend/package.json -Raw|ConvertFrom-Json).scripts.build -notmatch '^tsc --noEmit && '){
  Invoke-DawCheck "typecheck" $npm @("--prefix","frontend","run","typecheck")
 }
 Invoke-DawCheck "lint" $npm @("--prefix","frontend","run","lint")
 $vitest=@("--prefix","frontend","run","test:unit","--","--maxWorkers=1")
 if($Suite -eq "focus"){
  $files=switch($Slice){
   "intent" {"Teacher15","sourceLabel"}
   "dialogue" {"Teacher15","app"}
   "evidence" {"playback","Teacher15","wavWindow10"}
   "teaching" {"studyReview","reviewSchedule","submissionMetrics"}
  }
  $vitest=@("--prefix","frontend","exec","--","vitest","run","--root","frontend","--maxWorkers=1")+@($files|ForEach-Object {"src/"+$_+".test"})
 }
 Invoke-DawCheck "unit" $npm $vitest
 # Retain all failed logs and collect fast diagnostics, then stop before build and Edge.
 if($script:failures){
  Write-Output "Failed prerequisites. See status.jsonl in $env:DAW_RUN."
  exit 1
 }
 Invoke-DawCheck "build" $npm @("--prefix","frontend","run","build")
 if($script:success -and (Test-Path frontend/dist/index.html)){
  $script:buildId=(Get-ChildItem frontend/dist -File -Recurse | Sort-Object FullName | Get-FileHash | ForEach-Object {$_.Hash}) -join "-"
  Set-Content "$env:DAW_RUN/build.sha256" $script:buildId
  $env:DAW_PC_INDEX=Join-Path $env:DAW_RUN "fresh-index"
  Invoke-DawCheck "index" $py @("-c","from coach import knowledge as k;import os;from pathlib import Path;print(k.build(Path(os.environ['DAW_PC_INDEX'])))")
  if(!$script:success){throw "No private FTS index"}
  $script:buildId+="-"+((Get-ChildItem $env:DAW_PC_INDEX -File|Sort-Object FullName|Get-FileHash|ForEach-Object {$_.Hash}) -join "-")
  if($Suite -in "pc","final"){
   Invoke-DawCheck "edge" $npm ($pc+@("--output="+(Join-Path $env:DAW_RUN "results")))
   Invoke-DawCheck "ids" $py @("-m","tools.verify_pc13",$env:DAW_RUN)
  }
  if($Suite -ne "pc"){
   Invoke-DawCheck "selection" $npm ($pc+$Cases+@("--list"))
   if(!$script:success){throw "Selection returned no tests"}
   $modes=@($Flags)
   if($Suite -in "matrix","final"){$modes=@("00","10","01","11")}
   foreach($mode in $modes){
    $env:DAW_GRAPH12=$mode[0]
    $env:DAW_AGENT12=$mode[1]
    $Flags=$mode
    $env:DAW_KB=Join-Path $env:DAW_RUN "kb-$mode"
    $env:DAW_LIBRARY=Join-Path $env:DAW_RUN "db-$mode.sqlite3"
    Invoke-DawCheck "edge-$mode" $npm ($pc+$Cases+@("--output="+(Join-Path $env:DAW_RUN "results-$mode")))
    Invoke-DawCheck "ids-$mode" $py @("-m","tools.verify_pc13",$env:DAW_RUN,"--suffix=-$mode")
   }
  }
 }else{$script:failures++}
}
if($script:failures){exit 1}
exit 0
