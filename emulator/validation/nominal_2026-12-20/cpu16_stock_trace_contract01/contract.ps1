# G05 STOCK_TRACE_CONTRACT01. PowerShell 7. Pass the original STOCK_PROFILE_ADMISSION01 zip.
# Offline oracle only. Synthetic PIT periods in steps. No stock coordinator admission.
param([Parameter(Mandatory)][string]$Archive)
$ErrorActionPreference='Stop'
Set-StrictMode -Version Latest
function Assert-Trace($ok,$context) { if(!$ok){throw "Mismatch $context"} }
Assert-Trace ((Get-FileHash -LiteralPath $Archive).Hash -eq '8a83d226a32b22c022b873beebc396f6ec560dbc57eab6cfa7377fd2f4713cae') 'archive'
$zip=[IO.Compression.ZipFile]::OpenRead((Resolve-Path $Archive).Path)
function Read-Trace($name){
    $reader=[IO.StreamReader]::new($zip.GetEntry("early/$name.jsonl").Open())
    try { $reader.ReadToEnd() -split '\r?\n' | Where-Object {$_} | ConvertFrom-Json }
    finally { $reader.Dispose() }
}
function Get-MainOutcome([bool]$ready,$period){
    if(!$ready){return 'BOUND_OTHER'}
    if($null -eq $period){return 'BOUND_WAIT'}
    return 'MAIN_RETURN'
}
function Test-QspiFrame($frame){
    $timeout=$frame.delay -ge 255
    return ($frame.polls -eq [Math]::Min(255,1+[int]$frame.delay) -and $frame.timeout -eq $timeout)
}
try {
    $irq=0
    $adjacent=0
    $counts=@{}
    $seen=@{}
    foreach($rom in '05269833AH','05269833AI','05293190AC','05032017AA'){
        $handler=if($rom -eq '05269833AH'){33402}else{33604}
        foreach($prefix in 'main_','ccf_'){
            $ready=$prefix -eq 'ccf_'
            foreach($r in Read-Trace "$prefix$rom"){
                $key="$rom/$prefix/$($r.mode)/$($r.period)"
                Assert-Trace (!$seen.ContainsKey($key) -and $r.mode -in 'warm','cold' -and $r.period -in $null,256,1024,4096) $key
                $seen[$key]=$true
                Assert-Trace ($r.rom -eq $rom -and $r.picr -eq 0x338 -and $r.pitr -eq 7 -and $r.handler -eq $handler -and !$r.in_irq) $key
                Assert-Trace ($r.vector -eq ($r.picr -band 255) -and $r.level -eq (($r.picr -shr 8) -band 7)) $key
                Assert-Trace ($r.status -eq (Get-MainOutcome $ready $r.period)) $key
                if($ready){Assert-Trace ($r.ccf -and $r.ccf_reads -eq 1) $key}
                Assert-Trace (($r.irq_events.Count -gt 0) -eq ($null -ne $r.period)) $key
                $last=-1
                foreach($e in $r.irq_events){
                    Assert-Trace ($e.step -ge $last -and $e.return_step -gt $e.step -and $e.return_step -le $r.main_steps) "$key timing"
                    Assert-Trace ($e.before.Count -eq 9 -and $e.after.Count -eq 9 -and ($e.before -join ',') -ceq ($e.after -join ',')) "$key RTI"
                    Assert-Trace ($e.pit_after -eq ($e.pit_before+1) -and $e.loop_after -eq ($e.loop_before+1)) "$key counters"
                    if($e.step -eq $last){$adjacent++; Write-Output "$key adjacent IRQ at $last"}
                    $last=$e.return_step
                    $irq++
                }
            }
        }
        foreach($case in Read-Trace $rom){
            if($case.kind -eq 'summary'){continue}
            foreach($frame in $case.early_frames){
                Assert-Trace (Test-QspiFrame $frame) "$rom QSPI"
                $counts[[string]$frame.delay]++
            }
        }
    }
    Assert-Trace ($seen.Count -eq 64 -and $irq -eq 1163 -and $adjacent -eq 2) 'coverage'
    Assert-Trace ($counts.Count -eq 4 -and $counts['0'] -eq 688 -and $counts['1'] -eq 44 -and $counts['254'] -eq 44 -and $counts['255'] -eq 84) 'QSPI coverage'
    "PASS 64 Main traces / $irq IRQ returns / 860 early QSPI frames"
} finally { $zip.Dispose() }
