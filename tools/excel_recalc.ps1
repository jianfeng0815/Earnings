# Recalculate workbook in real Excel, save values-only copy for comparison, export sheet PDFs for visual review.
param([string]$In, [string]$OutValues, [string]$PdfDir)
$x = New-Object -ComObject Excel.Application
$x.Visible = $false; $x.DisplayAlerts = $false
try {
  $wb = $x.Workbooks.Open((Resolve-Path $In).Path)
  $x.CalculateFull()
  $wb.SaveAs($OutValues, 51)
  if ($PdfDir) {
    New-Item -ItemType Directory -Force -Path $PdfDir | Out-Null
    foreach ($ws in $wb.Worksheets) {
      $ws.PageSetup.Orientation = 2
      $ws.PageSetup.Zoom = $false
      $ws.PageSetup.FitToPagesWide = 1
      $ws.PageSetup.FitToPagesTall = $false
      $ws.ExportAsFixedFormat(0, (Join-Path $PdfDir ($ws.Name + ".pdf")))
    }
  }
  $wb.Close($false)
} finally { $x.Quit(); [System.Runtime.InteropServices.Marshal]::ReleaseComObject($x) | Out-Null }
"ok"
