param([Parameter(Mandatory=$true)][string]$DocumentPath,[Parameter(Mandatory=$true)][string]$PdfPath,[Parameter(Mandatory=$true)][string]$LayoutPath,[switch]$ReadOnlyExport)
$ErrorActionPreference='Stop'
$taskRoot=[System.IO.Path]::GetFullPath((Join-Path $PSScriptRoot '..'))
$taskDocPath=[System.IO.Path]::GetFullPath($DocumentPath)
$taskPdfPath=[System.IO.Path]::GetFullPath($PdfPath)
$taskLayoutPath=[System.IO.Path]::GetFullPath($LayoutPath)
foreach($taskTarget in @($taskDocPath,$taskPdfPath,$taskLayoutPath)) {
    if(-not $taskTarget.StartsWith($taskRoot+[System.IO.Path]::DirectorySeparatorChar,[StringComparison]::OrdinalIgnoreCase)) { throw 'Only task-local files may be opened for update or exported.' }
}
$taskWord=$null;$taskDoc=$null
try {
    $taskWord=New-Object -ComObject Word.Application
    $taskWord.Visible=$false;$taskWord.DisplayAlerts=0;$taskWord.AutomationSecurity=3
    $taskDoc=$taskWord.Documents.Open($taskDocPath,$false,[bool]$ReadOnlyExport,$false)
    if($taskDoc.Revisions.Count -ne 0) { throw 'Unresolved revisions require a documented decision.' }
    $taskDoc.TrackRevisions=$false
    if(-not $ReadOnlyExport) {
        [void]$taskDoc.Fields.Update()
        foreach($taskToc in $taskDoc.TablesOfContents) { [void]$taskToc.Update() }
    }
    $taskDoc.Repaginate()
    if(-not $ReadOnlyExport) { foreach($taskToc in $taskDoc.TablesOfContents) { [void]$taskToc.UpdatePageNumbers() } }
    $taskDoc.Repaginate()
    $taskHeadings=@()
    foreach($taskP in $taskDoc.Paragraphs) {
        $taskStyle=[string]$taskP.Style.NameLocal
        if($taskStyle -match 'Heading|\u6807\u9898' -or $taskP.Range.Text -match '^(References|Appendix|Agency Letter|Abstract|Contents)') {
            $taskHeadings += [PSCustomObject]@{text=$taskP.Range.Text.Trim([char]13,[char]7);style=$taskStyle;physical_page=$taskP.Range.Information(3);adjusted_page=$taskP.Range.Information(1)}
        }
    }
    $taskInfo=[PSCustomObject]@{renderer='Microsoft Word';version=$taskWord.Version;pages=$taskDoc.ComputeStatistics(2);words=$taskDoc.ComputeStatistics(0);equations=$taskDoc.OMaths.Count;tables=$taskDoc.Tables.Count;inline_shapes=$taskDoc.InlineShapes.Count;comments=$taskDoc.Comments.Count;revisions=$taskDoc.Revisions.Count;headings=$taskHeadings}
    if(-not $ReadOnlyExport) { $taskDoc.Save() }
    $taskDoc.ExportAsFixedFormat($taskPdfPath,17)
    $taskInfo | ConvertTo-Json -Depth 7 | Set-Content -LiteralPath $taskLayoutPath -Encoding UTF8
    $taskInfo | Select-Object renderer,version,pages,words,equations,tables,inline_shapes,comments,revisions | ConvertTo-Json -Compress
} finally {
    if($null -ne $taskDoc) {$taskDoc.Close(0);[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($taskDoc)}
    if($null -ne $taskWord) {if($taskWord.Documents.Count -eq 0){$taskWord.Quit()};[void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($taskWord)}
}
