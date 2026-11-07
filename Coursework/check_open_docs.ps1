try {
    $word = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
    if ($word) {
        foreach ($d in $word.Documents) {
            Write-Output ("Open doc: " + $d.FullName)
        }
    }
} catch {
    Write-Output "Could not attach to Word: $_"
}

