# passos.ps1 <id> "13@1500 40 13 f ..." : tecla@espera(ms); f = foto; c480x300 = clique; junta as fotos em saida\vlr_f\j_f.png
param([int]$id,[string]$s)
$j="$(Split-Path $PSScriptRoot)\ferramentas\jogo.ps1";$d="$(Split-Path $PSScriptRoot)\saida_teste\";$n=0
foreach($t in $s.Split(' ')){$q=$t.Split('@');$e=if($q.Count -gt 1){[int]$q[1]}else{600}
 if($q[0] -eq 'f'){$n++;& $j foto $id "${d}j_$n.png"|Out-Null}
 elseif($q[0][0] -eq 'c'){$x=$q[0].Substring(1).Split('x');& $j clique $id "" ([int]$x[0]) ([int]$x[1])}
 else{& $j tecla $id $q[0]}
 Start-Sleep -m $e}
if($n){& 'python' -I "$(Split-Path $PSScriptRoot)\ferramentas\folha_fotos.py" "${d}j_" $n}
