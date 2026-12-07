<#
  One-click setup for the rescue + forensics USB.
  Start it by double-clicking SETUP.bat.

  1. Checks for Python (offers to install it with winget).
  2. Installs Ventoy on a USB stick you pick. THIS WIPES THAT STICK.
     Only USB disks are offered, never the disk Windows runs from,
     and you must type YES before anything is erased.
     If a Ventoy USB is already plugged in, it is reused and nothing is wiped.
  3. Runs fetch.py (download + hash check + copy), then menu.py (boot menu).
  4. Lists the few files you have to download by hand.

  Options (pass them to SETUP.bat):
    -DryRun     show what would happen; never installs Ventoy or copies tools
#>
param([switch]$DryRun, [switch]$Elevated)

$ErrorActionPreference = 'Stop'
$Here = Split-Path -Parent $MyInvocation.MyCommand.Path
$Manifest = Get-Content -Raw -LiteralPath (Join-Path $Here 'tools.json') | ConvertFrom-Json
$Cache = Join-Path $Here 'downloads\cache'

function Say($msg, $color = 'Gray') { Write-Host $msg -ForegroundColor $color }
function Step($msg) { Write-Host ''; Write-Host "== $msg" -ForegroundColor White }
# A click in the window turns on QuickEdit "Select" mode, which freezes the script at its next
# output line until Esc is pressed. Turn QuickEdit off while setup runs; put it back at the end.
Add-Type -Namespace RescueUsb -Name Con -MemberDefinition @'
[DllImport("kernel32.dll")] public static extern IntPtr GetStdHandle(int h);
[DllImport("kernel32.dll")] public static extern bool GetConsoleMode(IntPtr h, out uint m);
[DllImport("kernel32.dll")] public static extern bool SetConsoleMode(IntPtr h, uint m);
'@
$script:OldConsoleMode = $null
function Disable-QuickEdit {
    $h = [RescueUsb.Con]::GetStdHandle(-10)  # console input
    $m = [uint32]0
    if ([RescueUsb.Con]::GetConsoleMode($h, [ref]$m)) {
        $script:OldConsoleMode = $m
        # clear ENABLE_QUICK_EDIT_MODE (0x40), set ENABLE_EXTENDED_FLAGS (0x80) so the change sticks
        [void][RescueUsb.Con]::SetConsoleMode($h, (($m -band (-bnot [uint32]0x40)) -bor 0x80))
    }
}
function Restore-QuickEdit {
    if ($null -ne $script:OldConsoleMode) {
        [void][RescueUsb.Con]::SetConsoleMode([RescueUsb.Con]::GetStdHandle(-10), $script:OldConsoleMode)
    }
}

function Close-Setup($code) { Restore-QuickEdit; if ($Elevated) { Read-Host 'Press Enter to close' | Out-Null }; exit $code }
function Stop-Setup($msg) { Say "STOPPED: $msg" 'Red'; Close-Setup 1 }
function Ask-YesNo($q) { (Read-Host "$q [y/N]") -match '^(y|yes)$' }

# --- admin (installing Ventoy needs it) --------------------------------------
$isAdmin = ([Security.Principal.WindowsPrincipal][Security.Principal.WindowsIdentity]::GetCurrent()
           ).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)
if (-not $isAdmin -and -not $DryRun) {
    Say 'Asking Windows for admin rights (needed to set up the USB)...'
    $elevArgs = @('-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', "`"$PSCommandPath`"", '-Elevated')
    try { Start-Process powershell -Verb RunAs -ArgumentList $elevArgs }
    catch { Stop-Setup 'Admin rights were refused. Nothing was changed.' }
    Say 'Setup continues in the new admin window. You can close this one.'
    exit 0
}

Disable-QuickEdit
Say 'Rescue + forensics USB setup' 'White'
Say 'Every tool comes from its official site and is checked against a pinned SHA256.'
if ($DryRun) { Say 'DRY RUN: nothing will be wiped or copied.' 'Yellow' }

# --- 1. Python ----------------------------------------------------------------
Step '1/4  Python'
function Find-Python {
    foreach ($c in @('py', 'python')) {
        if (Get-Command $c -ErrorAction SilentlyContinue) {
            # "python" can be the Microsoft Store stub, which prints an error instead of a version
            $v = & $c -c "import sys; print('%d.%d' % sys.version_info[:2])" 2>$null
            if ($LASTEXITCODE -eq 0 -and $v -match '^3\.(\d+)$' -and [int]$Matches[1] -ge 10) { return $c }
        }
    }
    return $null
}
$Py = Find-Python
if (-not $Py) {
    Say 'Python 3.10 or newer was not found.' 'Yellow'
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Stop-Setup 'Install Python from https://www.python.org/downloads/ (tick "Add to PATH"), then run SETUP.bat again.'
    }
    if ($DryRun) { Stop-Setup 'DRY RUN: would offer to install Python 3.13 with winget.' }
    elseif (Ask-YesNo 'Install Python 3.13 from Microsoft''s winget now?') {
        winget install --id Python.Python.3.13 -e --accept-package-agreements --accept-source-agreements
        $env:Path = [Environment]::GetEnvironmentVariable('Path', 'Machine') + ';' +
                    [Environment]::GetEnvironmentVariable('Path', 'User')
        $Py = Find-Python
        if (-not $Py) { Stop-Setup 'Python installed, but Windows has not picked it up yet. Close this window and run SETUP.bat again.' }
    } else { Stop-Setup 'Python is needed for the download scripts.' }
}
Say "Using: $Py ($(& $Py --version))" 'Green'

# --- 2. space on this PC --------------------------------------------------------
$free = (Get-PSDrive -Name $Here.Substring(0, 1)).Free / 1GB
Say ("This PC has {0:N0} GB free on {1}:. The automatic downloads need about 25 GB (kept in downloads\cache so a re-run doesn't download again)." -f $free, $Here.Substring(0, 1))
if ($free -lt 30) {
    Say 'That may not be enough. Move this folder to a drive with more space, or delete downloads\cache after setup.' 'Yellow'
    if (-not $DryRun -and -not (Ask-YesNo 'Continue anyway?')) { Close-Setup 1 }
}

# --- 3. the USB -------------------------------------------------------------------
Step '2/4  USB drive'
function Get-VentoyLetter {
    $v = Get-Volume | Where-Object { $_.FileSystemLabel -eq 'Ventoy' -and $_.DriveLetter }
    if ($v) { return "$(@($v)[0].DriveLetter):" }
    return $null
}

$usb = Get-VentoyLetter
if ($usb) {
    Say "Found a Ventoy USB at $usb. It will be reused: nothing is wiped, tools already on it are skipped." 'Green'
} else {
    $boot = Get-Disk | Where-Object { $_.IsBoot -or $_.IsSystem } | ForEach-Object Number
    $disks = @(Get-Disk | Where-Object { $_.BusType -eq 'USB' -and $_.Number -notin $boot })
    if (-not $disks) { Stop-Setup 'No USB drive found. Plug in a USB stick (64 GB or bigger) and run SETUP.bat again.' }

    Say 'USB drives found:'
    foreach ($d in $disks) {
        $letters = (Get-Partition -DiskNumber $d.Number -ErrorAction SilentlyContinue |
                    Where-Object DriveLetter | ForEach-Object { "$($_.DriveLetter):" }) -join ' '
        Say ("  [{0}]  {1,-32} {2,6:N1} GB   {3}" -f $d.Number, $d.FriendlyName, ($d.Size / 1GB), $letters) 'White'
    }
    $pick = Read-Host 'Type the number in [ ] of the USB to set up (or press Enter to quit)'
    $disk = $disks | Where-Object { "$($_.Number)" -eq $pick.Trim() }
    if (-not $disk) { Stop-Setup 'No drive picked. Nothing was changed.' }
    if ($disk.Size -lt 60GB) {
        Say ("This drive is {0:N0} GB. The full set is about 52 GB, so some tools won't fit." -f ($disk.Size / 1GB)) 'Yellow'
    }

    Say ''
    Say ("EVERYTHING on '{0}' ({1:N1} GB) will be ERASED." -f $disk.FriendlyName, ($disk.Size / 1GB)) 'Red'
    if ((Read-Host 'Type YES (capital letters) to erase it and install Ventoy') -cne 'YES') {
        Stop-Setup 'Not confirmed. Nothing was changed.'
    }

    # download + verify Ventoy
    $vt = $Manifest.ventoy
    $zip = Join-Path $Cache ($vt.url -split '/')[-1]
    New-Item -ItemType Directory -Force -Path $Cache | Out-Null
    if (-not (Test-Path $zip)) {
        Say "Downloading Ventoy $($vt.version)..."
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        $ProgressPreference = 'SilentlyContinue'   # the progress bar makes downloads very slow in PowerShell 5
        Invoke-WebRequest -Uri $vt.url -OutFile $zip -UseBasicParsing
    }
    $got = (Get-FileHash -Algorithm SHA256 -LiteralPath $zip).Hash.ToLower()
    if ($got -ne $vt.sha256.ToLower()) {
        Remove-Item -LiteralPath $zip
        Stop-Setup "Ventoy download failed its hash check and was deleted. Expected $($vt.sha256), got $got"
    }
    Say 'Ventoy SHA256 OK' 'Green'

    $vdir = Join-Path $Here "downloads\ventoy-$($vt.version)"
    if (-not (Test-Path $vdir)) { Expand-Archive -LiteralPath $zip -DestinationPath (Join-Path $Here 'downloads') -Force }
    $exe = Get-ChildItem -LiteralPath $vdir -Filter 'Ventoy2Disk.exe' -Recurse | Select-Object -First 1
    if (-not $exe) { Stop-Setup "Ventoy2Disk.exe not found in $vdir" }

    # /GPT + Secure Boot support (on by default) + exFAT: same as the guide
    $vargs = @('VTOYCLI', '/I', "/PhyDrive:$($disk.Number)", '/GPT', '/FS:EXFAT')
    if ($DryRun) {
        Say "Would run: $($exe.FullName) $($vargs -join ' ')" 'Yellow'
    } else {
        $done = Join-Path $exe.DirectoryName 'cli_done.txt'
        Remove-Item -LiteralPath $done -ErrorAction SilentlyContinue
        Say 'Installing Ventoy (about 1 minute)...'
        Start-Process -FilePath $exe.FullName -ArgumentList $vargs -WorkingDirectory $exe.DirectoryName -Wait
        $t = 0
        while (-not (Test-Path $done) -and $t -lt 300) { Start-Sleep 2; $t += 2 }
        $result = if (Test-Path $done) { (Get-Content -Raw $done).Trim() } else { 'timeout' }
        if ($result -ne '0') {
            $log = Join-Path $exe.DirectoryName 'cli_log.txt'
            if (Test-Path $log) { Get-Content $log -Tail 15 | ForEach-Object { Say "  $_" } }
            Stop-Setup "Ventoy install failed (result: $result). See $log"
        }
        Say 'Ventoy installed.' 'Green'
        $t = 0
        while (-not ($usb = Get-VentoyLetter) -and $t -lt 60) { Start-Sleep 2; $t += 2 }
        if (-not $usb) { Stop-Setup 'Ventoy is installed but Windows has not given the USB a drive letter yet. Unplug it, plug it back in, and run SETUP.bat again.' }
        Say "Ventoy USB is $usb" 'Green'
    }
}

# --- 4. tools --------------------------------------------------------------------
Step '3/4  Choose, download, check and copy the tools'

# Categories = the boot menu folders, plus one for all the Windows portable tools.
function Get-Group($folder) { if ($folder -like 'Portable*') { 'Portable' } else { ($folder -split '/')[0..1] -join '/' } }
$GroupLabel = @{
    'ISO/01-WinPE' = 'Windows toolkit (boots)';   'ISO/02-Backup' = 'Backup + clone (boots)'
    'ISO/03-Disk' = 'Disk wipe (boots)';          'ISO/04-Diagnostics' = 'Hardware tests (boots)'
    'ISO/06-Antivirus' = 'Antivirus (boots)';     'ISO/07-Forensics' = 'Forensics (boots)'
    'ISO/08-Install' = 'Install an OS (boots)';   'ISO/09-Live' = 'Live systems (boots)'
    'Portable' = 'Windows tools (run inside Windows, small)'
}
$Groups = @($Manifest.items | Group-Object { Get-Group $_.folder } | Sort-Object Name)
$isoGroups = @($Groups.Name | Where-Object { $_ -ne 'Portable' })

Say 'What should go on the USB?'
Say '  [A] Everything, about 22 GB   (just press Enter)'
Say '  [I] Bootable ISOs only'
Say '  [T] Windows tools only (small, nothing to boot)'
Say '  [P] Pick categories'
$Skip = @()
switch ((Read-Host 'Your choice').Trim().ToUpper()) {
    'I' { $Skip = @('Portable') }
    'T' { $Skip = $isoGroups }
    'P' {
        # Keys match the USB boot menu numbers (ISO/07-Forensics -> 7); W = Windows tools
        $keys = @{}
        foreach ($g in $Groups) {
            $key = if ($g.Name -eq 'Portable') { 'W' } else { "$([int](($g.Name -split '/')[1] -replace '-.*'))" }
            $keys[$key] = $g.Name
            $names = @($g.Group.name)
            $list = if ($names.Count -gt 4) { ($names[0..2] -join ', ') + ", +$($names.Count - 3) more" } else { $names -join ', ' }
            $label = if ($GroupLabel[$g.Name]) { $GroupLabel[$g.Name] } else { $g.Name }
            Say ("  {0}. {1}: {2}" -f $key, $label, $list)
        }
        foreach ($tok in ((Read-Host 'Type what to SKIP, with spaces, e.g. 8 9 W (Enter = keep all)') -split '[\s,]+' | Where-Object { $_ })) {
            $k = $tok.ToUpper().TrimStart('0')
            if ($keys.ContainsKey($k)) { $Skip += $keys[$k] }
            else { Say "  Ignored '$tok' (not in the list)" 'Yellow' }
        }
    }
}
$Skip = @($Skip | Select-Object -Unique)
if ($Skip.Count -ge $Groups.Count) { Stop-Setup 'Everything was skipped, so there is nothing to copy. Run SETUP.bat again and pick something.' }
$SkipArgs = @()
if ($Skip) {
    Say ('Skipping: ' + (($Skip | ForEach-Object { if ($GroupLabel[$_]) { $GroupLabel[$_] } else { $_ } }) -join '; ')) 'Yellow'
    $SkipArgs = @('--skip', ($Skip -join ','))
} else { Say 'Getting everything.' 'Green' }
function Test-Skipped($folder) { $Skip -contains (Get-Group $folder) }

Push-Location $Here
try {
    if ($DryRun -or -not $usb) {
        Say "Would run: $Py fetch.py --usb <USB> $SkipArgs, then $Py menu.py --usb <USB>" 'Yellow'
        & $Py fetch.py --list @SkipArgs
    } else {
        & $Py fetch.py --usb $usb @SkipArgs
        $fetchFailed = $LASTEXITCODE -ne 0
        & $Py menu.py --usb $usb
        Copy-Item -LiteralPath (Join-Path $Here 'usb-README.txt') -Destination "$usb\README.txt" -Force
        Say 'Boot menu written and README.txt copied to the USB.' 'Green'
    }
} finally { Pop-Location }

# --- 5. by hand ------------------------------------------------------------------
Step '4/4  Files you download by hand'
Say 'These need a sign-up form, a torrent, or a Microsoft download page, so no script can fetch them:'
foreach ($m in $Manifest.manual) {
    if (Test-Skipped $m.folder) { continue }
    Say "  - $($m.name): $($m.source)  -> copy to USB\$($m.folder -replace '/', '\')"
}
foreach ($i in $Manifest.items) {
    if ($i.manual -and -not (Test-Skipped $i.folder)) { Say "  - $($i.name): $($i.url)  -> save the ISO to your Downloads folder (setup checks its hash and copies it)" }
}
Say 'Then double-click SETUP.bat again: it adds them to the boot menu.'
Say 'Running it again is safe: the USB is reused and only new files are copied.'

Write-Host ''
if ($fetchFailed) { Say 'Finished, but some downloads failed (listed above). Run SETUP.bat again to retry them.' 'Yellow' }
elseif ($DryRun) { Say 'Dry run finished. Nothing was changed.' 'Green' }
else { Say 'All done. Read docs\GUIDE.md for how to boot from the USB.' 'Green' }
Close-Setup 0
