# Restores the stock Windows Default cursor scheme.
$ErrorActionPreference = 'Stop'

$reg = 'HKCU:\Control Panel\Cursors'
$sysCursors = Join-Path $env:SystemRoot 'cursors'
$stock = [ordered]@{
    Arrow       = 'aero_arrow.cur'
    Help        = 'aero_helpsel.cur'
    AppStarting = 'aero_working.ani'
    Wait        = 'aero_busy.ani'
    Crosshair   = ''
    IBeam       = ''
    NWPen       = 'aero_pen.cur'
    No          = 'aero_unavail.cur'
    SizeNS      = 'aero_ns.cur'
    SizeWE      = 'aero_ew.cur'
    SizeNWSE    = 'aero_nwse.cur'
    SizeNESW    = 'aero_nesw.cur'
    SizeAll     = 'aero_move.cur'
    UpArrow     = 'aero_up.cur'
    Hand        = 'aero_link.cur'
}

foreach ($k in $stock.Keys) {
    $v = if ($stock[$k]) { Join-Path $sysCursors $stock[$k] } else { '' }
    Set-ItemProperty -Path $reg -Name $k -Value $v -Type ExpandString
}
foreach ($k in 'Pin', 'Person') {
    Remove-ItemProperty -Path $reg -Name $k -ErrorAction SilentlyContinue
}
Set-ItemProperty -Path $reg -Name '(default)' -Value 'Windows Default'
Set-ItemProperty -Path $reg -Name 'Scheme Source' -Value 2 -Type DWord

Add-Type -Namespace Win32 -Name CurRestore -MemberDefinition '[DllImport("user32.dll", SetLastError=true)] public static extern bool SystemParametersInfo(uint a, uint b, IntPtr c, uint d);'
$ok = [Win32.CurRestore]::SystemParametersInfo(0x0057, 0, [IntPtr]::Zero, 0)
Write-Output "SPI_SETCURSORS = $ok"
if (-not $ok) { exit 1 }
