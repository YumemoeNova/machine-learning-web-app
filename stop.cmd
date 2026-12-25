@echo off
setlocal
cd /d "%~dp0"
set "COURSE_PY=%CD%\.venv\Scripts\python.exe"
powershell.exe -NoProfile -Command "$jobs = Get-CimInstance Win32_Process -Filter \"Name='python.exe'\" | Where-Object { $_.ExecutablePath -eq $env:COURSE_PY -and $_.CommandLine -match ' -B run\.py\s*$' }; if (-not $jobs) { Write-Host 'Course launcher is not running.' }; foreach ($job in $jobs) { taskkill.exe /T /F /PID $job.ProcessId }"
