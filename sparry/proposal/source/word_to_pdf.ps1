param([string]$File)
$ErrorActionPreference='Stop'
if($File -like '*.docx'){ $w=New-Object -ComObject Word.Application; $w.Visible=$false; $w.DisplayAlerts=0
 try{ $d=$w.Documents.Open($File,$false,$true); $d.ExportAsFixedFormat(($File -replace 'docx$','pdf'),17,$false,0,0,1,1,0,$true,$true,1); "$(Split-Path $File -Leaf) $($d.ComputeStatistics(2)) pages"; $d.Close($false) } finally { $w.Quit() } }
