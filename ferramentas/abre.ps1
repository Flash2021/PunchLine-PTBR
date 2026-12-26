# abre.ps1 "<passos>" : abre a copia de teste, tela cheia, comeca novo jogo (rota.lua decide a cena) e faz os passos
param([string]$s)
$R="$(Split-Path $PSScriptRoot)"
$p=Start-Process -PassThru -WorkingDirectory "$R\teste" "$R\teste\Game.exe"; Start-Sleep 13; "id $($p.Id)"
& $R\ferramentas\passos.ps1 $p.Id "13@1300 13@1300 13@1800 122@1500 13@2500 68@2500 68@1500 68@2500 $s"; if($p.HasExited){"FECHOU"}

