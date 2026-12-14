$ErrorActionPreference = 'Stop'
$fontSource = Join-Path (Split-Path $PSScriptRoot -Parent) 'fonts'
$fontTarget = Join-Path $env:LOCALAPPDATA 'Microsoft\Windows\Fonts'
New-Item -ItemType Directory -Force -Path $fontTarget | Out-Null
$fontRegistry = 'HKCU:\Software\Microsoft\Windows NT\CurrentVersion\Fonts'
New-Item -Path $fontRegistry -Force | Out-Null
Add-Type -TypeDefinition @'
using System;
using System.Runtime.InteropServices;
public class ObriyFontLoader {
 [DllImport("gdi32.dll", CharSet=CharSet.Unicode)] public static extern int AddFontResourceEx(string path, uint flags, IntPtr reserved);
 [DllImport("user32.dll", CharSet=CharSet.Unicode, SetLastError=true)] public static extern IntPtr SendMessageTimeout(IntPtr hWnd, uint msg, IntPtr wParam, IntPtr lParam, uint flags, uint timeout, out IntPtr result);
}
'@
$fontManifest = Get-Content -LiteralPath (Join-Path $fontSource 'manifest.json') -Raw | ConvertFrom-Json
foreach ($fontItem in $fontManifest) {
 $fontFile = Join-Path $fontTarget $fontItem.file
 Copy-Item -LiteralPath (Join-Path $fontSource $fontItem.file) -Destination $fontFile -Force
 New-ItemProperty -Path $fontRegistry -Name ($fontItem.family + ' ' + $fontItem.weight + ' (TrueType)') -Value $fontFile -PropertyType String -Force | Out-Null
 [ObriyFontLoader]::AddFontResourceEx($fontFile,0,[IntPtr]::Zero) | Out-Null
}
$fontSignalResult = [IntPtr]::Zero
[ObriyFontLoader]::SendMessageTimeout([IntPtr]0xffff,0x001D,[IntPtr]::Zero,[IntPtr]::Zero,2,1000,[ref]$fontSignalResult) | Out-Null
Write-Output ('Installed for the current Windows user: ' + $fontManifest.Count + ' fonts')
