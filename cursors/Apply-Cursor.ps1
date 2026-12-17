# Installs and applies the DotArrow cursor scheme for the current user (no admin required).
$ErrorActionPreference = 'Stop'

$sourceDir = $PSScriptRoot
$installDir = Join-Path $env:LOCALAPPDATA 'Cursors\DotArrow'
$map = [ordered]@{
    Arrow       = 'dot_arrow.cur'
    Help        = 'dot_help.cur'
    AppStarting = 'dot_working.ani'
    Wait        = 'dot_busy.ani'
    Crosshair   = 'dot_cross.cur'
    IBeam       = 'dot_beam.cur'
    NWPen       = 'dot_pen.cur'
    No          = 'dot_no.cur'
    SizeNS      = 'dot_ns.cur'
    SizeWE      = 'dot_ew.cur'
    SizeNWSE    = 'dot_nwse.cur'
    SizeNESW    = 'dot_nesw.cur'
    SizeAll     = 'dot_move.cur'
    UpArrow     = 'dot_up.cur'
    Hand        = 'dot_link.cur'
    Pin         = 'dot_pin.cur'
    Person      = 'dot_person.cur'
}

foreach ($f in $map.Values) {
    if (-not (Test-Path (Join-Path $sourceDir $f))) {
        throw "Missing cursor file: $f"
    }
}

New-Item -ItemType Directory -Force -Path $installDir | Out-Null
$sameDir = ([IO.Path]::GetFullPath($sourceDir).TrimEnd('\') -ieq [IO.Path]::GetFullPath($installDir).TrimEnd('\'))
if (-not $sameDir) {
    foreach ($f in $map.Values) {
        Copy-Item -Path (Join-Path $sourceDir $f) -Destination (Join-Path $installDir $f) -Force
    }
}

$reg = 'HKCU:\Control Panel\Cursors'
foreach ($k in $map.Keys) {
    Set-ItemProperty -Path $reg -Name $k -Value (Join-Path $installDir $map[$k]) -Type ExpandString
}
Set-ItemProperty -Path $reg -Name '(default)' -Value 'DotArrow'
Set-ItemProperty -Path $reg -Name 'Scheme Source' -Value 1 -Type DWord

$schemes = "$reg\Schemes"
if (-not (Test-Path $schemes)) {
    New-Item -Path $schemes | Out-Null
}
$list = ($map.Keys | ForEach-Object { Join-Path $installDir $map[$_] }) -join ','
Set-ItemProperty -Path $schemes -Name 'DotArrow' -Value $list -Type ExpandString

Add-Type -Namespace Win32 -Name CurApply -MemberDefinition '[DllImport("user32.dll", SetLastError=true)] public static extern bool SystemParametersInfo(uint a, uint b, IntPtr c, uint d);'
$ok = [Win32.CurApply]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)
Write-Output "Installed to: $installDir"
Write-Output "SPI_SETCURSORS = $ok"
if (-not $ok) { exit 1 }
