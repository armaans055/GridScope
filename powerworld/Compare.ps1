# Open four separate PowerWorld windows and solve each case.
param([string]$Simulator = "C:\Program Files\PowerWorld\Simulator Education-Evalution 24\pwrworld.exe")
$ErrorActionPreference = 'Stop'
if (!(Test-Path -LiteralPath $Simulator)) { throw "Set -Simulator to your pwrworld.exe path." }
foreach ($case in @(
    @{Folder='fleet\night'; Name='All_12_at_75kW'; Campus=1.9; Warm=2.1},
    @{Folder='fleet\peak'; Name='All_12_at_150kW'; Campus=3.6; Warm=3.8},
    @{Folder='fleet\group_b'; Name='0200_Buses_07_to_12'; Campus=1.9; Warm=2.1},
    @{Folder='fleet\group_a'; Name='0000_Buses_01_to_06'; Campus=1.9; Warm=2.1}
)) {
    $dir=Join-Path $env:TEMP ("GridScope-"+[guid]::NewGuid().ToString('N'))
    New-Item -ItemType Directory -Path $dir | Out-Null
    $base=Join-Path $dir $case.Name
    foreach ($ext in 'raw','pwd') {
        Copy-Item -LiteralPath (Join-Path $PSScriptRoot "$($case.Folder)\grid.$ext") -Destination "$base.$ext"
    }
    @"
SCRIPT
{
OpenCase("$base.raw",PTI33);
OpenOneline("$base.pwd","",MAX,YES);
EnterMode(RUN);
SetData(Load,[BusNum,LoadID,LoadSMW],[6,"1",$($case.Warm)]);
SolvePowerFlow(RECTNEWT);
SetData(Load,[BusNum,LoadID,LoadSMW],[6,"1",$($case.Campus)]);
SolvePowerFlow(RECTNEWT);
SaveData("$dir\flows.aux",AUX,BRANCH,[BusNum,BusNum:1,LineCircuit,LineStatus,LineMW,LineMVR,LineMW:1,LineMVR:1],[]);
SaveData("$dir\chargers.aux",AUX,LOAD,[BusNum,LoadID,LoadMW,LoadMVR],[]);
LogSave("$dir\solve.log",NO);
}
"@ | Set-Content -LiteralPath "$base.aux" -Encoding ascii
    $proc=Start-Process -FilePath $Simulator -ArgumentList ('"'+$base+'.aux"') -WorkingDirectory $dir -WindowStyle Normal -PassThru
    Write-Output "$($case.Name)  $dir  $($proc.Id)"
    for ($i=0;$i -lt 60 -and !(Test-Path "$dir\solve.log");$i++) {Start-Sleep -Milliseconds 500}
    if (!(Test-Path "$dir\solve.log")) {throw "Check $($case.Name) in PowerWorld"}
    if ((Select-String -Path "$dir\solve.log" -Pattern 'Successful Power Flow Solution').Count -ne 2) {throw "Check solver messages"}
    if ((Compare-Object (Get-Content "$dir\chargers.aux") (Get-Content "$PSScriptRoot\$($case.Folder)\chargers.aux"))) {throw "Charger loads differ from the saved run"}
    if ((Compare-Object (Get-Content "$dir\flows.aux") (Get-Content "$PSScriptRoot\$($case.Folder)\branches.aux"))) {throw 'Branch exports differ from the saved run'}
}

