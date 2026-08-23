# Exports the Phase-2 deliverables to PDF into ieee/phase2/pdf/.
#
#   powershell -ExecutionPolicy Bypass -File ieee/phase2/export_pdf.ps1
#
# NOTE ON THE DETAILED REPORT: it is NOT exported here. Build it with
#   ieee/.venv/Scripts/python.exe ieee/phase2/report/build_report_pdf.py
# which typesets it directly with XeLaTeX. That path is preferred because it
#   * populates the table of contents / list of figures automatically, and
#   * renders the Lean and Python listings' Unicode operators, which the
#     installed monospace fonts lack (Word silently drops them).
#
# This script covers the PowerPoint decks, the concise report, and the
# conference-paper copy.
#
# TROUBLESHOOTING (both hit during development):
#   * Office COM hangs after a force-kill of WINWORD/POWERPNT: the Document
#     Recovery pane blocks automation. The script clears the Resiliency keys.
#   * Office COM also hangs when C: is nearly full — it needs scratch space
#     for PDF export. Free space on C: if exports stall.

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$out  = Join-Path $here "pdf"
if (-not (Test-Path $out)) { New-Item -ItemType Directory -Path $out | Out-Null }

# Clear Office recovery state, which blocks COM automation after a force-kill
foreach ($v in @("14.0", "15.0", "16.0")) {
  foreach ($app in @("Word", "PowerPoint")) {
    $k = "HKCU:\Software\Microsoft\Office\$v\$app\Resiliency"
    if (Test-Path $k) { Remove-Item $k -Recurse -Force -ErrorAction SilentlyContinue }
  }
}

$wdExportFormatPDF = 17
$ppSaveAsPDF = 32

# ------------------------------------------------- concise report (Word) ----
$src = Join-Path $here "report\RegContest_Phase2_Report_Concise_IEEE.docx"
if (Test-Path $src) {
  try {
    $word = New-Object -ComObject Word.Application
    $word.Visible = $false; $word.DisplayAlerts = 0
    $word.Options.UpdateLinksAtOpen = $false
    # Open read-WRITE: updating a TOC in a ReadOnly document blocks on an
    # invisible prompt. Closed with $false, so the source is never modified.
    $doc = $word.Documents.Open($src, $false, $false, $false)
    foreach ($toc in $doc.TablesOfContents) { $toc.Update() }
    $pages = $doc.ComputeStatistics(2)
    $doc.ExportAsFixedFormat((Join-Path $out "RegContest_Phase2_Report_Concise_IEEE.pdf"), $wdExportFormatPDF)
    $doc.Close($false); $word.Quit()
    Write-Output ("wrote RegContest_Phase2_Report_Concise_IEEE.pdf  ({0} pages)" -f $pages)
  } catch { Write-Output "Word export failed: $($_.Exception.Message)" }
}

# ---------------------------------------------------------- decks (PPT) ----
$decks = Get-ChildItem (Join-Path $here "presentations") -Filter *.pptx -ErrorAction SilentlyContinue
if ($decks) {
  try {
    $ppt = New-Object -ComObject PowerPoint.Application
    foreach ($f in $decks) {
      $pres = $ppt.Presentations.Open($f.FullName, $true, $false, $false)
      $pres.SaveAs((Join-Path $out ($f.BaseName + ".pdf")), $ppSaveAsPDF)
      $pres.Close()
      Write-Output "wrote $($f.BaseName).pdf"
    }
    $ppt.Quit()
  } catch { Write-Output "PowerPoint export failed: $($_.Exception.Message)" }
}

# ------------------------------------------------- conference paper copy ----
$paper = Join-Path $here "..\paper\RegContest_Conference_Paper_IEEE.pdf"
if (Test-Path $paper) {
  Copy-Item $paper (Join-Path $out "RegContest_Conference_Paper_IEEE.pdf") -Force
  Write-Output "wrote RegContest_Conference_Paper_IEEE.pdf (copied from ieee/paper/RegContest_Conference_Paper_IEEE.pdf)"
}

Write-Output ""
Get-ChildItem $out -Filter *.pdf | ForEach-Object {
  "{0,8:N0} KB  {1}" -f ($_.Length / 1KB), $_.Name
}
