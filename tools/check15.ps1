param(
 [ValidateSet("baseline","stage","list","matrix","final","pc","python")] [string]$Suite="stage",
 [ValidateSet("00","01","10","11")] [string]$Flags="00",
 [string[]]$Cases=@("actions13.spec","course13.spec","memory13.spec","journey13.spec","windows14.spec","memory14.spec","inspect14.spec","fl-main35.spec","coach12.spec","evidence12.spec","windows15.spec","journeys15.spec"),
 [guid]$RunId=[guid]::NewGuid()
)
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONUTF8="1"
$env:DAW_RUN=Join-Path $PWD ".local-grading/v15/$RunId"
$again=Test-Path $env:DAW_RUN
if(!$again){New-Item -ItemType Directory $env:DAW_RUN | Out-Null}
$stamp=Join-Path $env:DAW_RUN "inputs.sha256"
$inputs=@($Suite,$Flags,($Cases -join ","),(& git rev-parse HEAD),(& .\.venv\Scripts\python.exe --version),(& node --version))
$paths=& git -c core.quotepath=false ls-files --cached --others --exclude-standard
if($LASTEXITCODE){throw "Cannot fingerprint checkout"}
foreach($path in $paths){
 if(Test-Path -LiteralPath $path -PathType Leaf){$inputs+="$path $((Get-FileHash -LiteralPath $path).Hash)"}
}
$hash=[BitConverter]::ToString([Security.Cryptography.SHA256]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($inputs -join "`n")))
if($again){
 if((Get-Content -LiteralPath $stamp -Raw).Trim() -ne $hash){throw "Inputs changed. Start a new run."}
}else{Set-Content -LiteralPath $stamp -Value $hash}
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
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE,Env:DAW_LIVE13,Env:DAW_LIVE14,Env:DAW_LIVE15 -ErrorAction SilentlyContinue
$py=".\.venv\Scripts\python.exe"
$npm="npm.cmd"
$script:failures=0
$env:DAW_RUN
function Invoke-DawCheck([string]$Step,[string]$Program,[string[]]$Arguments) {
 $prefix=Join-Path $env:DAW_RUN $Step
 $script:success=$false
 $marker="$prefix.done"
 if($again -and $Step -ne "build" -and (Test-Path $marker) -and (Test-Path "$prefix.out") -and (Test-Path "$prefix.err")){
  $previous=(Get-Content $marker -Raw).Trim()
  if($previous -eq "$hash $((Get-FileHash "$prefix.out").Hash) $((Get-FileHash "$prefix.err").Hash) $script:buildId"){
   $script:success=$true
   Write-Output "$Step resumed"
   return
  }
 }
 Set-Content $marker "pending"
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
   if($file -eq "$prefix.err" -and $s -match "Exception in callback|Traceback [(]most recent call last[)]|UnhandledPromiseRejection|Fatal Python error"){
    $code=1
   }
   $s=$s.Replace($PWD.Path,"<repo>").Replace($env:USERPROFILE,"<home>") -replace 'AIza[\w-]{35}|(?i:x-goog-api-key|authorization|GEMINI_API_KEY)[^\r\n]*','[redacted]'
   Set-Content -LiteralPath $file -Value $s -Encoding UTF8
  }
 }
 if($code -eq 0 -and ($Step -eq "python" -or $Step -like "edge*" -or $Step -eq "list")){
  $log=Get-Content "$prefix.out" -Raw
  if($Step -eq "list"){
   if($log -notmatch 'Total: [1-9]\d* tests'){ $code=1 }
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
  Set-Content $marker "$hash $((Get-FileHash "$prefix.out").Hash) $((Get-FileHash "$prefix.err").Hash) $script:buildId"
 }
}
$pc=@("--prefix","frontend","run","test:e2e:pc","--","--workers=1")
if($Suite -in "final","list","pc"){
 Invoke-DawCheck "list" $npm ($pc+@("--list"))
}
if($Suite -notin "list","pc","matrix"){
 $tests=@("tests/test_review120.py","tests/test_review130.py","tests/test_review140.py")
 if($Suite -eq "final"){$tests=@()}
 elseif($Suite -ne "baseline"){
  $tests+=@(Get-ChildItem tests/test_*.py | Where-Object {$_.BaseName -match "(?:13|14|15)$"} | ForEach-Object {"tests/"+$_.Name})
 }
 Invoke-DawCheck "python" $py (@("-m","pytest","-v","--tb=short")+$tests)
}
if($Suite -notin "python","list"){
 foreach($job in "lint","typecheck"){Invoke-DawCheck $job $npm @("--prefix","frontend","run",$job)}
 Invoke-DawCheck "unit" $npm @("--prefix","frontend","run","test:unit","--","--maxWorkers=1")
 Invoke-DawCheck "build" $npm @("--prefix","frontend","run","build")
 if($script:success -and (Test-Path frontend/dist/index.html)){
  $script:buildId=(Get-ChildItem frontend/dist -File -Recurse | Sort-Object FullName | Get-FileHash | ForEach-Object {$_.Hash}) -join "-"
  if($Suite -in "pc","final"){
   Invoke-DawCheck "edge" $npm ($pc+@("--output="+(Join-Path $env:DAW_RUN "results")))
   Invoke-DawCheck "ids" $py @("-m","tools.verify_pc13",$env:DAW_RUN)
  }
  if($Suite -ne "pc"){
   $modes=@($Flags)
   if($Suite -in "matrix","final"){$modes=@("00","10","01","11")}
   foreach($mode in $modes){
    $env:DAW_GRAPH12=$mode[0]
    $env:DAW_AGENT12=$mode[1]
    $Flags=$mode
    $env:DAW_KB=Join-Path $env:DAW_RUN "kb-$mode"
    $env:DAW_LIBRARY=Join-Path $env:DAW_RUN "db-$mode.sqlite3"
    Invoke-DawCheck "edge-$mode" $npm ($pc+$Cases+@("--output="+(Join-Path $env:DAW_RUN "results-$mode")))
   }
  }
 }else{$script:failures++}
}
if($script:failures){exit 1}
exit 0
