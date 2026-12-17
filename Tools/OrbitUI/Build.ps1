$ErrorActionPreference = "Stop"
$framework = "C:\Windows\Microsoft.NET\Framework64\v4.0.30319"
$root = (Resolve-Path -LiteralPath "$PSScriptRoot\..\..").Path
$builder = Join-Path $root 'Saved\Authoring\OrbitGraphics.exe'
& "$framework\csc.exe" /nologo /reference:System.Xaml.dll /codepage:65001 "/out:$builder" "/reference:$framework\WPF\WindowsBase.dll" "/reference:$framework\WPF\PresentationCore.dll" "/reference:$framework\WPF\PresentationFramework.dll" "$PSScriptRoot\OrbitGraphics.cs" "$PSScriptRoot\VoyageArt.cs" "$PSScriptRoot\FieldArt.cs" "$PSScriptRoot\AscensionArt.cs" "$PSScriptRoot\PilotArt.cs"
if ($LASTEXITCODE) {throw 'UI build failed'}
& $builder "$root\ArtSource\OrbitUI" @args
if ($LASTEXITCODE) {throw 'UI export failed'}
