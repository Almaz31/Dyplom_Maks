param(
    [Parameter(Mandatory = $true)][string]$DocumentPath,
    [string]$AppendixPath
)

$ErrorActionPreference = 'Stop'
$resolvedPath = (Resolve-Path -LiteralPath $DocumentPath).Path
$createdApplication = $false
$openedDocument = $false
try {
    try {
        $wordApplication = [Runtime.InteropServices.Marshal]::GetActiveObject('Word.Application')
    } catch {
        $wordApplication = New-Object -ComObject Word.Application
        $wordApplication.Visible = $false
        $createdApplication = $true
    }
    $wordDocument = $null
    foreach ($candidate in $wordApplication.Documents) {
        if ($candidate.FullName -eq $resolvedPath) {
            $wordDocument = $candidate
            break
        }
    }
    if ($null -eq $wordDocument) {
        $wordDocument = $wordApplication.Documents.Open($resolvedPath)
        $openedDocument = $true
    }
    if ($AppendixPath) {
        $appendixFullPath = (Resolve-Path -LiteralPath $AppendixPath).Path
        $insertion = $wordDocument.Range($wordDocument.Content.End - 1, $wordDocument.Content.End - 1)
        $insertion.InsertBreak(7)
        $insertion.Collapse(0)
        $insertion.InsertFile($appendixFullPath)
    }
    $wordDocument.Repaginate()
    foreach ($contents in $wordDocument.TablesOfContents) {
        $contents.Update()
    }
    $wordDocument.Repaginate()
    foreach ($contents in $wordDocument.TablesOfContents) {
        $contents.UpdatePageNumbers()
    }
    $wordDocument.Save()
    Write-Output "Updated Word contents and page numbers."
} finally {
    if ($openedDocument -and $null -ne $wordDocument) {
        $wordDocument.Close(0)
    }
    if ($createdApplication -and $null -ne $wordApplication) {
        $wordApplication.Quit()
    }
}
