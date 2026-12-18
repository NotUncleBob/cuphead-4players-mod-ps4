#requires -Version 7.4
[CmdletBinding()]
param(
    [Parameter(Mandatory)][string]$Base,
    [Parameter(Mandatory)][string]$Update,
    [Parameter(Mandatory)][string]$Dlc,
    [Parameter(Mandatory)][string]$LibOrbisPkg,
    [string]$Python='python',
    [string]$Output='1.04.1.pkg'
)
$ErrorActionPreference='Stop'
function Confirm-InputFile([string]$FilePath,[string]$Expected) {
    $p=(Resolve-Path -LiteralPath $FilePath).Path
    if ((Get-FileHash -LiteralPath $p -Algorithm SHA256).Hash -ne $Expected) {
        throw "Unexpected SHA-256 for $p. Use the exact EU files listed in README.md."
    }
    Write-Host "Verified $Expected"
    return $p
}
function Invoke-BuildStep([string]$ScriptName,[string[]]$Options=@()) {
    & $Python -B (Join-Path $PSScriptRoot $ScriptName) @Options
    if ($LASTEXITCODE -ne 0){throw "Step failed: $ScriptName"}
}
$Output=$ExecutionContext.SessionState.Path.GetUnresolvedProviderPathFromPSPath($Output)
if (Test-Path -LiteralPath $Output) {throw "Output already exists: $Output"}
if (-not (Test-Path -LiteralPath (Split-Path -Parent $Output) -PathType Container)){throw 'Output directory does not exist'}
$src=(Resolve-Path -LiteralPath $LibOrbisPkg).Path
foreach($tool in @('node','clang','ld.lld',$Python)){ $null=Get-Command $tool -CommandType Application }
& $Python -B -c "from PIL import Image; import sys; assert sys.version_info >= (3,11) and __debug__"
if ($LASTEXITCODE -ne 0){throw 'Check Python and Pillow'}
$Base=Confirm-InputFile $Base 'BA60EBAD96C212510E4AAA83E74BDED7A370ADCE16AE3F89E920A8261D187AF9'
$Update=Confirm-InputFile $Update '53B3929612346E62A75574D79FE5C809458A89A22D04C8F3EF912CE038CE7A84'
$Dlc=Confirm-InputFile $Dlc 'F5033AFEE99CFD8C1F2779AFA9110428EABB3F65118DD18B5E87743A5BD1005A'
$work=[IO.Directory]::CreateTempSubdirectory('cuphead-4p-').FullName
$oldTemp=$env:TEMP
$oldTmp=$env:TMP
Push-Location -LiteralPath $work
try {
    $env:TEMP=$work
    $env:TMP=$work
    $stage=[IO.Directory]::CreateDirectory((Join-Path $work 'build')).FullName
    $inputs=Join-Path $work 'source'
    # Compile the pinned dependency locally. Keep its checkout read-only.
    $paths=@(Get-ChildItem -LiteralPath (Join-Path $src 'LibOrbisPkg') -Filter '*.cs' -File -Recurse | Where-Object { $_.FullName -notmatch '[\\/](bin|obj)[\\/]' -and $_.Name -notin @('AssemblyInfo.cs','PfsProperties.cs') } | ForEach-Object {$_.FullName})
    # Preserve the original update's file inventory. The base already supplies its own save metadata.
    $reader=Join-Path $src 'LibOrbisPkg/PFS/PfsProperties.cs'
    $local=Join-Path $work 'PfsProperties.cs'
    $txt=[IO.File]::ReadAllText($reader).Replace('if(isApp && props.RootDir.GetFile("sce_sys/keystone") == null)','if(props.VolumeType == GP4.VolumeType.pkg_ps4_app && props.RootDir.GetFile("sce_sys/keystone") == null)')
    if ($txt -eq [IO.File]::ReadAllText($reader)) {throw 'Unexpected project profile'}
    if (-not (Test-Path -LiteralPath $local)){[IO.File]::WriteAllText($local,$txt)}
    if ([IO.File]::ReadAllText($local) -ne $txt){throw 'Changed input'}
    $paths+=@($local,(Join-Path $src 'LibOrbisPkgTests/TestHelper.cs'),(Join-Path $PSScriptRoot 'Package.cs'))
    $paths=@($paths | Where-Object { [IO.Path]::GetFileName($_) -ne 'PFSCReader.cs'})
    $localReader=Join-Path $env:TEMP 'PFSCReader.cs'
    $readerText=[IO.File]::ReadAllText((Join-Path $src 'LibOrbisPkg/PFS/PFSCReader.cs'))
    if (-not $readerText.Contains('ds.Read(output, 0, hdr.BlockSz);')){throw 'Check LibOrbisPkg revision'}
    $readerText=$readerText.Replace('ds.Read(output, 0, hdr.BlockSz);','ds.ReadExactly(output, 0, hdr.BlockSz);')
    [IO.File]::WriteAllText($localReader,$readerText)
    $paths+=$localReader
    Add-Type -Path $paths -CompilerOptions '/unsafe','/define:CORE','/optimize' -IgnoreWarnings -WarningAction SilentlyContinue
    [GroundCuphead104]::Read($Update,$inputs,$false)
    [GroundCuphead104]::Read($Dlc,$inputs,$true)
    & clang -target x86_64-unknown-freebsd -c (Join-Path $PSScriptRoot 'coop.s') -o build/coop.o
    if ($LASTEXITCODE -ne 0){throw 'Assembly failed'}
    & ld.lld -T (Join-Path $PSScriptRoot 'coop.ld') --entry=choose_count -o build/coop.elf build/coop.o
    if ($LASTEXITCODE -ne 0){throw 'Link failed'}
    Invoke-BuildStep 'module.py'
    Invoke-BuildStep 'scene.py'
    Invoke-BuildStep 'pause_profiles.py' @('--emit')
    Invoke-BuildStep 'flight.py' @('source/atlas_chaliceplane','--emit')
    $candidate=Join-Path $work 'verified.pkg'
    [GroundCuphead104]::Run($Base,$inputs,$stage,$candidate)
    [IO.File]::Move($candidate,$Output,$false)
    Write-Host "Verified local package: $Output"
} finally {
    Pop-Location
    $env:TEMP=$oldTemp
    $env:TMP=$oldTmp
    # Only the fresh, private directory created by this run can be removed.
    $scratch=Get-Item -LiteralPath $work
    if ($scratch.Name.StartsWith('cuphead-4p-') -and !$scratch.LinkType -and
        $scratch.Parent.FullName -eq [IO.Path]::GetFullPath([IO.Path]::GetTempPath()).TrimEnd([IO.Path]::DirectorySeparatorChar)) {
        [IO.Directory]::Delete($scratch.FullName,$true)
    }
}
