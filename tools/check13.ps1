param(
 [ValidateSet("baseline","stage","final","pc","drums")] [string]$Suite="stage",
 [ValidateSet("00","01","10","11")] [string]$Flags="00",
 [string[]]$Cases=@("coach12.spec","evidence12.spec","loop12.spec")
)
$ErrorActionPreference="Stop"
Set-Location (Split-Path -Parent $PSScriptRoot)
$env:PYTHONUTF8="1"
$env:DAW_RUN=Join-Path $PWD (".local-grading/v13/$Suite-$Flags-"+[guid]::NewGuid())
New-Item -ItemType Directory $env:DAW_RUN | Out-Null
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
Remove-Item Env:GEMINI_API_KEY,Env:DAW_GEMINI_LIVE -ErrorAction SilentlyContinue
$py=".\.venv\Scripts\python.exe"
$npm="npm.cmd"
$script:failures=0
$env:DAW_RUN
function Invoke-DawCheck([string]$Step,[string]$Program,[string[]]$Arguments) {
 $prefix=Join-Path $env:DAW_RUN $Step
 $timer=[Diagnostics.Stopwatch]::StartNew()
 $ErrorActionPreference="Continue"
 & $Program @Arguments 1> "$prefix.out" 2> "$prefix.err"
 $code=$LASTEXITCODE
 $timer.Stop()
 $ErrorActionPreference="Stop"
 foreach($file in "$prefix.out","$prefix.err"){
  $s=Get-Content -LiteralPath $file -Raw
  if($s){
   $s=$s.Replace($PWD.Path,"<repo>").Replace($env:USERPROFILE,"<home>") -replace 'AIza[\w-]{35}|(?i:x-goog-api-key|authorization|GEMINI_API_KEY)[^\r\n]*','[redacted]'
   Set-Content -LiteralPath $file -Value $s -Encoding UTF8
  }
 }
 $result=[ordered]@{step=$Step;exit=$code;seconds=$timer.Elapsed.TotalSeconds;args=$Arguments;flags=$Flags}
 $json=ConvertTo-Json -InputObject $result -Compress
 Add-Content -Path "$env:DAW_RUN/status.jsonl" -Value $json -Encoding UTF8
 "$Step $code $($timer.Elapsed.TotalSeconds)"
 if($code -ne 0){$script:failures++}
}
if($Suite -eq "drums"){
 foreach($workers in 1,2){
  foreach($i in 1..3){
   Invoke-DawCheck "drums-$workers-$i" $npm @("--prefix","frontend","run","test:unit","--","--maxWorkers=$workers","src/drums10.test.ts","src/StudyPortfolio.test.ts")
  }
 }
} else {
 if($Suite -ne "pc"){
 Invoke-DawCheck "review" $py @("-m","pytest","-q","tests/test_review120.py","--tb=short")
 $tests=@("followup115","agent12","graph12","accept12","receipt_contract12","routing120","teaching12","gemini11")
 $files=@($tests|ForEach-Object {"tests/test_$_.py"})
 $files+=@(Get-ChildItem tests/test_*13.py|ForEach-Object {"tests/"+$_.Name})
 if($Suite -eq "final"){$files=@()}
 Invoke-DawCheck "python" $py (@("-m","pytest","-q","--tb=short")+$files)
 Invoke-DawCheck "retrieval" $py @("-m","tools.eval12","--sets","confirm12","--modes","fts","graph","agent","--seed","1201")
 }
 foreach($job in "lint","typecheck","build"){Invoke-DawCheck $job $npm @("--prefix","frontend","run",$job)}
 Invoke-DawCheck "unit" $npm @("--prefix","frontend","run","test:unit","--","--maxWorkers=2")
 $pc=@("--prefix","frontend","run","test:e2e:pc","--","--workers=1")
 if($Suite -in "final","pc"){
  $Cases=@()
  Invoke-DawCheck "list" $npm ($pc+@("--list"))
 }
 if((Test-Path frontend/dist/index.html) -and (Select-String -Path "$env:DAW_RUN/status.jsonl" -Pattern '"step":"build","exit":0')){
  Invoke-DawCheck "edge" $npm ($pc+$Cases+@("--output="+(Join-Path $env:DAW_RUN "results")))
 }
 if($Suite -in "final","pc"){
  if(!(Test-Path "$env:DAW_RUN/edge.out")){$script:failures++}
  else{Invoke-DawCheck "ids" $py @("-m","tools.verify_pc13",$env:DAW_RUN)}
 }
 Invoke-DawCheck "diff" "git" @("diff","--check")
}
if($script:failures){exit 1}
exit 0
