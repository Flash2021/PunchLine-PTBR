param([string]$acao,[int]$id=0,[string]$arg="",[int]$x=0,[int]$y=0)
Add-Type -AssemblyName System.Drawing,System.Windows.Forms
Add-Type @"
using System;using System.Runtime.InteropServices;
public class J{[StructLayout(LayoutKind.Sequential)]public struct R{public int l,t,r,b;}
[DllImport("user32.dll")]public static extern bool SetProcessDPIAware();
[DllImport("user32.dll")]public static extern bool GetWindowRect(IntPtr h,out R r);
[DllImport("user32.dll")]public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")]public static extern IntPtr GetForegroundWindow();
[DllImport("user32.dll")]public static extern bool SetCursorPos(int x,int y);
[DllImport("user32.dll")]public static extern void mouse_event(uint f,uint x,uint y,uint d,UIntPtr e);
[DllImport("user32.dll")]public static extern void keybd_event(byte v,byte s,uint f,UIntPtr e);
[DllImport("user32.dll")]public static extern uint MapVirtualKey(uint c,uint t);}
"@
[J]::SetProcessDPIAware()|Out-Null
$p=Get-Process -Id $id -ErrorAction Stop;$h=$p.MainWindowHandle
[J]::SetForegroundWindow($h)|Out-Null;Start-Sleep -m 200
if([J]::GetForegroundWindow() -ne $h){"AVISO: jogo sem foco"; if($acao -ne 'foto'){exit 2}}
$r=New-Object J+R;[J]::GetWindowRect($h,[ref]$r)|Out-Null
if($acao -eq 'tecla'){foreach($k in $arg.Split(',')){if([J]::GetForegroundWindow() -ne $h){"perdeu foco";break};$v=[byte][int]$k;$s=[byte][J]::MapVirtualKey($v,0);$x=if($v -ge 33 -and $v -le 40){1}else{0};[J]::keybd_event($v,$s,$x,[UIntPtr]::Zero);Start-Sleep -m 70;[J]::keybd_event($v,$s,($x -bor 2),[UIntPtr]::Zero);Start-Sleep -m 500}}
if($acao -eq 'clique'){[J]::SetCursorPos($r.l+$x,$r.t+$y)|Out-Null;Start-Sleep -m 150;[J]::mouse_event(2,0,0,0,[UIntPtr]::Zero);Start-Sleep -m 70;[J]::mouse_event(4,0,0,0,[UIntPtr]::Zero)}
if($acao -eq 'foto'){$w=$r.r-$r.l;$a=$r.b-$r.t;$b=New-Object Drawing.Bitmap $w,$a;$g=[Drawing.Graphics]::FromImage($b);$g.CopyFromScreen($r.l,$r.t,0,0,$b.Size);$b.Save($arg);"$w x $a"}
