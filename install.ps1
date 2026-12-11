# Installs Sip Pet for the current Windows user. No administrator rights needed.
#
#   powershell -ExecutionPolicy Bypass -File install.ps1              install or update
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Autostart   ...and start at login
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Uninstall   remove (keeps settings)
param([switch]$Autostart, [switch]$Uninstall)
$ErrorActionPreference = "Stop"

$app = Join-Path $env:LOCALAPPDATA "SipPet"
$menuLink = Join-Path ([Environment]::GetFolderPath("Programs")) "Sip Pet.lnk"
$loginLink = Join-Path ([Environment]::GetFolderPath("Startup")) "Sip Pet.lnk"

if ($Uninstall) {
    Remove-Item $menuLink, $loginLink -ErrorAction SilentlyContinue
    # only delete the folder if it really is our installation
    if (Test-Path (Join-Path $app "main.py")) { Remove-Item $app -Recurse -Force }
    Write-Host "Sip Pet is removed. Your settings stay in $HOME\.sip-pet."
    exit 0
}

if (Get-Command py -ErrorAction SilentlyContinue) { $python = "py" }
elseif (Get-Command python -ErrorAction SilentlyContinue) { $python = "python" }
else { throw "Python is not installed. Get it from https://www.python.org/downloads/" }

Write-Host "Installing Sip Pet into $app"
New-Item -ItemType Directory -Force $app | Out-Null
Remove-Item (Join-Path $app "*.py") -ErrorAction SilentlyContinue
Get-ChildItem (Join-Path $PSScriptRoot "*.py") |
    Where-Object { $_.Name -notlike "test_*" } |
    Copy-Item -Destination $app
Copy-Item (Join-Path $PSScriptRoot "requirements.txt") $app
Copy-Item (Join-Path $PSScriptRoot "fonts") $app -Recurse -Force

$venvPython = Join-Path $app ".venv\Scripts\python.exe"
if (-not (Test-Path $venvPython)) { & $python -m venv (Join-Path $app ".venv") }
Write-Host "Fetching PySide6 (about 100 MB the first time)..."
& $venvPython -m pip install --quiet --upgrade -r (Join-Path $app "requirements.txt")
if ($LASTEXITCODE -ne 0) { throw "Could not install PySide6." }
$icon = Join-Path $app "icon.ico"
& $venvPython (Join-Path $app "icon.py") $icon

function New-AppShortcut($path) {
    $link = (New-Object -ComObject WScript.Shell).CreateShortcut($path)
    $link.TargetPath = Join-Path $app ".venv\Scripts\pythonw.exe"    # no console window
    $link.Arguments = '"' + (Join-Path $app "main.py") + '"'
    $link.WorkingDirectory = $app
    $link.IconLocation = $icon
    $link.Save()
}

New-AppShortcut $menuLink
if ($Autostart) {
    New-AppShortcut $loginLink
    Write-Host "Sip Pet will start when you log in."
}
Write-Host ""
Write-Host "Done! Start 'Sip Pet' from the Start menu."
