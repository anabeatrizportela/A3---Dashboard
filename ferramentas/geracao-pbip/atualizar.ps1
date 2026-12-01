param([switch]$Refresh)
$ErrorActionPreference = 'Stop'
$bin = "C:\Program Files\Microsoft Power BI Desktop\bin"
Add-Type -Path "$bin\Microsoft.PowerBI.Tabular.dll"
Add-Type -Path "$bin\Microsoft.PowerBI.AdomdClient.dll"
$ws = Get-ChildItem "$env:LOCALAPPDATA\Microsoft\Power BI Desktop\AnalysisServicesWorkspaces\AnalysisServicesWorkspace_d523e664-5725-4b37-bed5-bc6b3cbaaf5b\Data\msmdsrv.port.txt"
$porta = [IO.File]::ReadAllText($ws.FullName, [Text.Encoding]::Unicode).Trim()
"porta: $porta"
$srv = New-Object Microsoft.AnalysisServices.Tabular.Server
$srv.Connect("localhost:$porta")
$db = $srv.Databases[0]
"tabelas: " + $db.Model.Tables.Count + " / medidas: " + $db.Model.Tables['seg_ocorrencia_mensal'].Measures.Count
if ($Refresh) {
  $db.Model.RequestRefresh([Microsoft.AnalysisServices.Tabular.RefreshType]::Full)
  $r = $db.Model.SaveChanges()
  "refresh: " + $r.XmlaResults.Count + " mensagens"
  foreach ($x in $r.XmlaResults) { foreach ($m in $x.Messages) { "  " + $m.Description } }
}
$srv.Disconnect()
$c = New-Object Microsoft.AnalysisServices.AdomdClient.AdomdConnection "Data Source=localhost:$porta"; $c.Open()
$cmd = $c.CreateCommand()
$cmd.CommandText = 'EVALUATE ROW("BOs",[Total de BOs],"Letalidade",[Letalidade violenta],"MDIP",[Mortes por intervencao do Estado],"Roubos",[Roubos],"Furtos",[Furtos],"Estelionato",[Estelionato],"TaxaLetal",[Taxa de letalidade violenta (100 mil)])'
$rd = $cmd.ExecuteReader(); while ($rd.Read()) { for ($i=0;$i -lt $rd.FieldCount;$i++) { "{0} = {1}" -f $rd.GetName($i), $rd.GetValue($i) } }; $rd.Close()
$c.Close()
