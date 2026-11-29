# One-shot rebuild of the Receivables Workbook: HTML -> PDF -> site -> Google Drive folder.
# Screenshots/flows are converted into img\ beforehand (see the conversion step in this session's notes / build from ScreenShots\Fresh_2026-11-28\IR).
$ErrorActionPreference = 'Stop'
$wb  = $PSScriptRoot
$dst = 'G:\My Drive\Treasures\BluePrint\IRSuite50\ReceivablesWorkbook'
$chrome = 'C:\Program Files\Google\Chrome\Application\chrome.exe'

python -I (Join-Path $wb 'build.py')
$pdf = Join-Path $wb 'Receivables_Workbook.pdf'; if (Test-Path $pdf) { Remove-Item $pdf }
$url = 'file:///' + ($wb -replace '\\', '/') + '/workbook.html'
Start-Process $chrome -ArgumentList '--headless=new', '--disable-gpu', "--user-data-dir=$wb\prof", '--no-pdf-header-footer',
  '--virtual-time-budget=15000', "--print-to-pdf=$pdf", $url -Wait -NoNewWindow 2>$null
python -I (Join-Path $wb 'site.py')

New-Item -ItemType Directory -Force (Join-Path $dst 'source\img') | Out-Null
Remove-Item (Join-Path $dst 'IRReceivables') -Recurse -Force -ErrorAction SilentlyContinue
Copy-Item (Join-Path $wb 'site') (Join-Path $dst 'IRReceivables') -Recurse -Force
Compress-Archive -Path (Join-Path $wb 'site\*') -DestinationPath (Join-Path $dst 'IRReceivables_site.zip') -Force
foreach ($f in 'build.py', 'site.py', 'style.css', 'viewer.html', 'workbook.html', 'rebuild.ps1') { Copy-Item (Join-Path $wb $f) (Join-Path $dst 'source') -Force }
Copy-Item (Join-Path $wb 'img\*') (Join-Path $dst 'source\img') -Recurse -Force
'done'
