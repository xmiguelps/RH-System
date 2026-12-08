param($Entrada,$Saida)
$w = New-Object -ComObject Word.Application
$w.Visible = $false
$w.DisplayAlerts = 0
try {
  $d = $w.Documents.Open($Entrada, $false, $true)
  $d.ExportAsFixedFormat($Saida, 17)
  $d.Close($false)
} finally { $w.Quit() }
