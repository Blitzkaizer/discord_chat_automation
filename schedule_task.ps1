# Trigger: Daily at 6:00 PM (18:00)

# 1. Check for Administrative privileges (required to write to Task Scheduler)
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)

if (-not $isAdmin) {
    Write-Host "This script needs to run as Administrator to register the Task Scheduler job." -ForegroundColor Yellow
    Write-Host "Requesting elevation..." -ForegroundColor Cyan
    Start-Process powershell -Verb RunAs -ArgumentList "-NoProfile -ExecutionPolicy Bypass -File `"$PSCommandPath`""
    Exit
}

# 2. Define task variables
$taskName = "DailyAutomatedDiscordVideo"
$projectDir = "E:\discord_chat_automation"
$venvDir = Join-Path $projectDir "venv"
$pythonPath = Join-Path $venvDir "Scripts\python.exe"
$pythonwPath = Join-Path $venvDir "Scripts\pythonw.exe"
$scriptPath = Join-Path $projectDir "main.py"

# Verify project directory
if (-not (Test-Path $projectDir)) {
    Write-Error "Project directory '$projectDir' does not exist."
    Exit
}

# 3. Handle Virtual Environment setup if missing
if (-not (Test-Path $pythonPath)) {
    Write-Host "Virtual environment not found. Setting up venv..." -ForegroundColor Cyan
    # Try using system python or look for the Python path
    $sysPython = "python"
    
    # Check if python is in PATH
    try {
        Start-Process $sysPython -ArgumentList "--version" -NoNewWindow -Wait -ErrorAction Stop
    } catch {
        # Fallback to E:\auto-news-video's python if available
        $fallbackPython = "E:\auto-news-video\venv\Scripts\python.exe"
        if (Test-Path $fallbackPython) {
            Write-Host "System python not in PATH. Using E:\auto-news-video Python to boostrap venv..." -ForegroundColor Yellow
            $sysPython = $fallbackPython
        } else {
            Write-Error "Python executable not found in PATH or at fallback locations. Please install Python."
            Exit
        }
    }
    
    # Create venv
    Write-Host "Creating virtual environment at $venvDir..." -ForegroundColor Cyan
    Start-Process $sysPython -ArgumentList "-m venv `"$venvDir`"" -NoNewWindow -Wait
    
    # Verify installation
    if (-not (Test-Path $pythonPath)) {
        Write-Error "Failed to create virtual environment."
        Exit
    }
}

# 4. Ensure dependencies are installed
Write-Host "Upgrading pip and installing requirements..." -ForegroundColor Cyan
$pipPath = Join-Path $venvDir "Scripts\pip.exe"
Start-Process $pipPath -ArgumentList "install --upgrade pip" -NoNewWindow -Wait
Start-Process $pipPath -ArgumentList "install -r `"$projectDir\requirements.txt`"" -NoNewWindow -Wait

if (-not (Test-Path $scriptPath)) {
    Write-Error "Main script not found at '$scriptPath'."
    Exit
}

Write-Host "`nRegistering Scheduled Task: $taskName" -ForegroundColor Cyan
Write-Host "Project Directory: $projectDir"
Write-Host "Schedule: Daily at 6:00 PM"
Write-Host "Execution Path: run_automation.bat"

# 5. Create Task Action
# We use run_hidden.vbs to launch the batch file silently without bringing up a command window
$vbsPath = Join-Path $projectDir "run_hidden.vbs"
$action = New-ScheduledTaskAction -Execute "wscript.exe" -Argument "`"$vbsPath`"" -WorkingDirectory $projectDir

# 6. Create Task Trigger (6:00 PM Daily)
$trigger = New-ScheduledTaskTrigger -Daily -At "6:00PM"

# 7. Create Task Settings
# WakeToRun allows waking up laptop/PC from sleep to run the video render & upload
$settings = New-ScheduledTaskSettingsSet -AllowStartIfOnBatteries -DontStopIfGoingOnBatteries -StartWhenAvailable -WakeToRun -ExecutionTimeLimit (New-TimeSpan -Hours 2)

# 8. Register Task
try {
    Register-ScheduledTask -TaskName $taskName -Action $action -Trigger $trigger -Settings $settings -Description "Daily automated Discord funny chat video rendering and YouTube uploader." -Force
    Write-Host "`nSuccess: Scheduled task '$taskName' has been registered successfully!" -ForegroundColor Green
    Write-Host "It will run daily at 6:00 PM. You can monitor it in the Windows Task Scheduler app." -ForegroundColor Green
} catch {
    Write-Error "Failed to register scheduled task: $_"
}

Write-Host "`nComplete!"
