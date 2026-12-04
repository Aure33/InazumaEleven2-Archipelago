# (Re)lance le BizHawk de recherche de Claude avec la télécommande (ou une autre session Lua).
# Ne ferme que les EmuHawk dont la ligne de commande contient « BizHawk-research » : jamais celui de l'utilisateur.
#   powershell.exe -ExecutionPolicy Bypass -File restart_research.ps1                  # relancer avec remote.lua
#   powershell.exe -ExecutionPolicy Bypass -File restart_research.ps1 -Lua <session>   # ex. trace_session.luases
#   powershell.exe -ExecutionPolicy Bypass -File restart_research.ps1 -NoStart         # seulement fermer
#   powershell.exe -ExecutionPolicy Bypass -File restart_research.ps1 -Rom ie2_bliz_en.nds  # autre ROM de Claude
param([switch]$NoStart, [string]$Lua = "$env:USERPROFILE\archipelago\ie2_research\remote.lua", [string]$Rom = "ie2_fire_en.nds")
$research = "$env:USERPROFILE\archipelago"
Get-CimInstance Win32_Process -Filter "Name='EmuHawk.exe'" | ForEach-Object {
  if ($_.CommandLine -like "*BizHawk-research*") { Stop-Process -Id $_.ProcessId; "ferme $($_.ProcessId)" } else { "laisse $($_.ProcessId)" }
}
Start-Sleep 3
if (-not $NoStart) {
  (Start-Process -FilePath "$research\BizHawk-research\EmuHawk.exe" -ArgumentList "--lua=$Lua", "$research\ie2_research\$Rom" -PassThru).Id
}
