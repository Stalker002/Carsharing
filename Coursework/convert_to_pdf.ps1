param(
    [string]$DocxPath,
    [string]$PdfPath
)

$word = New-Object -ComObject Word.Application
$word.Visible = $false
try {
    $doc = $word.Documents.Open($DocxPath)
    
    # Update all fields and Table of Contents
    try {
        foreach ($toc in $doc.TablesOfContents) {
            $toc.Update()
        }
    } catch {
        Write-Output "TOC update note: $_"
    }
    
    try {
        $doc.Fields.Update()
    } catch {
        Write-Output "Fields update note: $_"
    }

    $pages = $doc.ComputeStatistics(2) # 2 = wdStatisticPages
    Write-Output "TOTAL_PAGES:$pages"
    
    $doc.Save()
    # 17 is wdFormatPDF
    $doc.SaveAs([ref]$PdfPath, [ref]17)
    $doc.Close([ref]0)
    Write-Output "Successfully converted $DocxPath to $PdfPath"
} catch {
    Write-Error "Error during PDF conversion: $_"
} finally {
    $word.Quit()
}
