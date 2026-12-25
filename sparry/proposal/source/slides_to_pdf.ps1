param([string]$File)
# exports one deck to PDF; quits PowerPoint only if it was not already running
$ErrorActionPreference='Stop'; $had=[bool](Get-Process POWERPNT -EA SilentlyContinue); $p=New-Object -ComObject PowerPoint.Application
try{ foreach($f in $File.Split('|')){ $d=$p.Presentations.Open($f,-1,0,0); $d.SaveAs(($f -replace 'pptx$','pdf'),32); "$(Split-Path $f -Leaf) $($d.Slides.Count) slides"; $d.Close() } } finally { if(-not $had){$p.Quit()} }
