param(
    [string]$DocxPath,
    [string]$OutJsonPath
)

if (-not $DocxPath -or -not (Test-Path $DocxPath)) {
    $target = Get-ChildItem -Path $PSScriptRoot -Filter "*.docx" | Where-Object { $_.Name -like "*Каршеринг*" -or $_.Name -like "*carshare*" } | Select-Object -First 1
    if ($target) {
        $DocxPath = $target.FullName
    }
}
if (-not $OutJsonPath) {
    $OutJsonPath = Join-Path $PSScriptRoot "pagemap.json"
}

Write-Output "Opening: $DocxPath"

$word = New-Object -ComObject Word.Application
$word.Visible = $false
$word.DisplayAlerts = 0
try {
    $word.Options.UpdateFieldsAtPrint = $false
    $word.Options.UpdateLinksAtPrint = $false

    $doc = $word.Documents.Open($DocxPath, $false, $true, $false, "", "", $false, "", "", 0, 0, $false, $true)
    $doc.Repaginate()
    
    $totalPages = $doc.ComputeStatistics(2)
    $map = @{}
    $map["total_pages"] = $totalPages
    
    foreach ($p in $doc.Paragraphs) {
        $t = $p.Range.Text.Trim()
        if (-not $t) { continue }
        
        $key = $null
        if ($t -match "^\u0412\u0412\u0415\u0414\u0415\u041d\u0418\u0415") { $key = "intro" }
        elseif ($t -match "^1\s+\u041f\u041e\u0421\u0422\u0410\u041d\u041e\u0412\u041a\u0410") { $key = "sec1" }
        elseif ($t -match "^1\.1") { $key = "sec1_1" }
        elseif ($t -match "^1\.2") { $key = "sec1_2" }
        elseif ($t -match "^1\.3") { $key = "sec1_3" }
        elseif ($t -match "^1\.4") { $key = "sec1_4" }
        elseif ($t -match "^2\s+\u041f\u0420\u041e\u0415\u041a\u0422\u0418\u0420\u041e\u0412\u0410\u041d\u0418\u0415") { $key = "sec2" }
        elseif ($t -match "^2\.1") { $key = "sec2_1" }
        elseif ($t -match "^2\.2") { $key = "sec2_2" }
        elseif ($t -match "^2\.3") { $key = "sec2_3" }
        elseif ($t -match "^2\.4") { $key = "sec2_4" }
        elseif ($t -match "^3\s+\u041f\u0420\u041e\u0413\u0420\u0410\u041c\u041c\u041d\u0410\u042f") { $key = "sec3" }
        elseif ($t -match "^3\.1") { $key = "sec3_1" }
        elseif ($t -match "^3\.2") { $key = "sec3_2" }
        elseif ($t -match "^4\s+\u0422\u0415\u0421\u0422\u0418\u0420\u041e\u0412\u0410\u041d\u0418\u0415") { $key = "sec4" }
        elseif ($t -match "^5\s+\u041f\u0420\u0418\u041c\u0415\u041d\u0415\u041d\u0418\u0415") { $key = "sec5" }
        elseif ($t -match "^5\.1") { $key = "sec5_1" }
        elseif ($t -match "^5\.2") { $key = "sec5_2" }
        elseif ($t -match "^\u0417\u0410\u041a\u041b\u042e\u0427\u0415\u041d\u0418\u0415") { $key = "conclusion" }
        elseif ($t -match "^\u0421\u041f\u0418\u0421\u041e\u041a\s+\u0418\u0421\u041f") { $key = "references" }
        elseif ($t -match "^\u041f\u0420\u0418\u041b\u041e\u0416\u0415\u041d\u0418\u0415\s+[\u0410A]") { $key = "appendix_a" }
        
        if ($key -and (-not $map.ContainsKey($key))) {
            $page = $p.Range.Information(3) # wdActiveEndPageNumber
            if ($page -gt 2) {
                $map[$key] = $page
                if ($key -eq "appendix_a") { break }
            }
        }
    }
    
    $doc.Close([ref]0)
    
    $json = $map | ConvertTo-Json -Compress
    [System.IO.File]::WriteAllText($OutJsonPath, $json, [System.Text.Encoding]::UTF8)
    Write-Output "PAGE_MAP:$json"
} catch {
    Write-Output "ERROR_DETAIL: $($_.Exception.ToString())"
} finally {
    if ($word) {
        $word.Quit([ref]0)
        [System.Runtime.Interopservices.Marshal]::ReleaseComObject($word) | Out-Null
    }
}
