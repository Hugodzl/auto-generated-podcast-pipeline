# Registers the daily missed-run check (rabbit_hole/watchdog.py): it posts to
# Discord once 8 days pass without a successful run. Re-run any time; -Force
# replaces in place.
$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
# pythonw, not python: no console window popping up every day.
$python = Join-Path $root ".venv\Scripts\pythonw.exe"
if (-not (Test-Path $python)) { throw "venv python not found: $python (run 'uv sync')" }

$action  = New-ScheduledTaskAction -Execute $python -Argument "-m rabbit_hole.watchdog" -WorkingDirectory $root
$trigger = New-ScheduledTaskTrigger -Daily -At 12pm
# The check takes seconds, so let it run on battery and catch up after sleep.
$settings = New-ScheduledTaskSettingsSet -ExecutionTimeLimit (New-TimeSpan -Minutes 5) `
                                         -StartWhenAvailable `
                                         -AllowStartIfOnBatteries `
                                         -DontStopIfGoingOnBatteries `
                                         -MultipleInstances IgnoreNew
Register-ScheduledTask -TaskName "RabbitHoleWatchdog" -Action $action -Trigger $trigger `
                       -Settings $settings -Force | Out-Null

$next = (Get-ScheduledTaskInfo -TaskName "RabbitHoleWatchdog").NextRunTime
Write-Host "Registered 'RabbitHoleWatchdog'. Next check: $next"
