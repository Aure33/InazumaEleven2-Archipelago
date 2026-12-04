# Capture une fenêtre (sans la mettre au premier plan) dans ie2_research\remote\win.png ; par défaut celle d'EmuHawk.
param([string]$Out = "$env:USERPROFILE\archipelago\ie2_research\remote\win.png", [string]$Title = "BizHawk", [string]$Process = "EmuHawk")
Add-Type -AssemblyName System.Drawing
Add-Type @"
using System; using System.Runtime.InteropServices; using System.Text; using System.Collections.Generic;
public class WS {
  public delegate bool EnumProc(IntPtr h, IntPtr p);
  [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc f, IntPtr p);
  [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr h, out uint pid);
  [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
  [DllImport("user32.dll")] public static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
  [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
  [DllImport("user32.dll")] public static extern bool PrintWindow(IntPtr h, IntPtr hdc, uint flags);
  public struct RECT { public int L, T, R, B; }
  public static List<IntPtr> Of(uint pid) { var l = new List<IntPtr>(); EnumWindows((h, p) => { uint q; GetWindowThreadProcessId(h, out q); if (q == pid && IsWindowVisible(h)) l.Add(h); return true; }, IntPtr.Zero); return l; }
}
"@
$n = 0
foreach ($h in [WS]::Of([uint32](Get-Process $Process)[0].Id)) {
  $s = New-Object System.Text.StringBuilder 256; [void][WS]::GetWindowText($h, $s, 256)
  if (-not $s.ToString().Contains($Title)) { continue }
  $r = New-Object WS+RECT; [void][WS]::GetWindowRect($h, [ref]$r)
  $bmp = New-Object System.Drawing.Bitmap ($r.R - $r.L), ($r.B - $r.T)
  $g = [System.Drawing.Graphics]::FromImage($bmp); $dc = $g.GetHdc()
  [void][WS]::PrintWindow($h, $dc, 3); $g.ReleaseHdc($dc)
  $file = if ($n -eq 0) { $Out } else { $Out -replace "\.png$", "_$n.png" }
  $bmp.Save($file); $n++
  Write-Output "fenêtre « $s » $($r.L),$($r.T) -> $($r.R),$($r.B) : $file"
}
