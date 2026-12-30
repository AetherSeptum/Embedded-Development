param(
    [string]$Pptx,
    [string]$OutDir,
    [int]$Width = 1600,
    [int]$Height = 900
)
$ErrorActionPreference = "Stop"
$app = New-Object -ComObject PowerPoint.Application
try {
    $pres = $app.Presentations.Open($Pptx, $true, $false, $false)
    $i = 1
    foreach ($slide in $pres.Slides) {
        $out = Join-Path $OutDir ("slide{0:D2}.png" -f $i)
        $slide.Export($out, "PNG", $Width, $Height)
        $i++
    }
    $pres.Close()
}
finally {
    $app.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($app) | Out-Null
}
Write-Output "rendered"
