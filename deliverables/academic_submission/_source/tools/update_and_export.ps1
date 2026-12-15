# Refresh the fields (TOC, list of figures, list of tables, page numbers) of each
# generated .docx in Microsoft Word, save it, and export a print-ready PDF beside it.
# Usage: powershell -ExecutionPolicy Bypass -File update_and_export.ps1 <docx> [<docx> ...]
param([Parameter(ValueFromRemainingArguments = $true)][string[]]$Files)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    foreach ($f in $Files) {
        $full = (Resolve-Path $f).Path
        $doc = $word.Documents.Open($full, $false, $false, $false)
        # two passes: page numbers in the TOC depend on the TOC's own length
        for ($pass = 0; $pass -lt 2; $pass++) {
            $doc.Fields.Update() | Out-Null
            foreach ($t in $doc.TablesOfContents) { $t.Update() | Out-Null }
            foreach ($t in $doc.TablesOfFigures) { $t.Update() | Out-Null }
            $doc.Repaginate()
        }
        $doc.Save()
        $pdf = [System.IO.Path]::ChangeExtension($full, ".pdf")
        # 17 = PDF; 0 = optimise for print; 0 = whole document; 0 = content only;
        # include properties; keep IRM; 1 = bookmarks from headings; structure tags; bitmap missing fonts; not PDF/A
        $doc.ExportAsFixedFormat($pdf, 17, $false, 0, 0, 1, 1, 0, $true, $true, 1, $true, $true, $false)
        $pages = $doc.ComputeStatistics(2)
        $doc.Close(0)
        Write-Output ("exported {0} ({1} pages)" -f (Split-Path $pdf -Leaf), $pages)
    }
}
finally {
    $word.Quit()
    [System.Runtime.InteropServices.Marshal]::ReleaseComObject($word) | Out-Null
}
