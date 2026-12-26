# episodios.ps1 "<cenas>" : abre cada cena na copia, avanca umas falas e guarda a folha em saida_teste\ep_<cena>.png
param([string]$l)
$F="$(Split-Path $PSScriptRoot)";$k=(1..6|%{'68'}) -join ',';$s=(1..6|%{"$k@1200 f"}) -join ' '
foreach($c in $l.Split(',')){ & 'C:\Program Files\Git\bin\bash.exe' $F/ferramentas/cena.sh $c|Out-Null
 & $F\ferramentas\abre.ps1 "68@4000 $s"; Copy-Item $F\saida_teste\j_f.png "$F\saida_teste\ep_$c.png"
 Get-Process Game -EA SilentlyContinue|?{$_.Path -like "$F\teste*"}|Stop-Process -Confirm:$false; Start-Sleep 2; "$c ok"}
