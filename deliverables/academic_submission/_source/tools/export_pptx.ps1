# Export a .pptx to PDF with Microsoft PowerPoint.
# Usage: powershell -ExecutionPolicy Bypass -File export_pptx.ps1 <pptx>
param([string]$File)
$full = (Resolve-Path $File).Path
$pdf = [System.IO.Path]::ChangeExtension($full, ".pdf")
$pp = New-Object -ComObject PowerPoint.Application
try {
    $pres = $pp.Presentations.Open($full, $true, $false, $false)  # read-only, untitled no, no window
    $pres.SaveAs($pdf, 32)  # 32 = ppSaveAsPDF
    Write-Output ("exported {0} ({1} slides)" -f (Split-Path $pdf -Leaf), $pres.Slides.Count)
    $pres.Close()
}
finally {
    $pp.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($pp) | Out-Null
}
