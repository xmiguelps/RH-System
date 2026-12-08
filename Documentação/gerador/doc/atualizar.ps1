param($Entrada,$SaidaDocx,$SaidaPdf)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($Entrada)
  $d.Repaginate()
  if ($d.TablesOfContents.Count -gt 0) { $d.TablesOfContents.Item(1).Update() }
  $d.Fields.Update() | Out-Null
  $d.Repaginate()
  if ($d.TablesOfContents.Count -gt 0) { $d.TablesOfContents.Item(1).Update() }
  "paginas: " + $d.ComputeStatistics(2)
  $d.SaveAs2($SaidaDocx, 16)
  $d.ExportAsFixedFormat($SaidaPdf, 17)
  $d.Close($false)
} finally { $w.Quit() }
