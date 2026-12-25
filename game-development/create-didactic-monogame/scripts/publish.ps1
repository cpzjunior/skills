#requires -Version 7.4
<#
.SYNOPSIS
    Builds the release packages of the game: one per operating system, plus web and Android on request.

.DESCRIPTION
    This file is the same in every game (it comes from the create-didactic-monogame skill), so
    it finds the project, the name and the version by itself. Change it in the skill, not here.

    1. Reads <Version> from the game's .csproj and checks that GameInfo.Version (shown on the
       main menu) says the same thing.
    2. Runs every test in Release.
    3. Publishes a self-contained build for each runtime: players do not need to install .NET.
    4. Adds README.md (its images and videos point to GitHub), LICENSE and the font licenses,
       packs each build and prints its SHA-256.

    Output: artifacts/release/<version>/<Game>-<version>-<runtime>.zip (.tar.gz for Linux and
    macOS, because it keeps the permission to run the game). The folder of the version is
    deleted first, and artifacts/ is ignored by git.

    Release builds never contain the debug keys (F9/F10): they only exist with #if DEBUG.

.PARAMETER Runtimes
    .NET runtime identifiers to publish. Default: every desktop system MonoGame supports.
    The macOS build is a plain folder, not a signed .app bundle.

.PARAMETER Web
    Also publishes src/<Game>.Web (WebAssembly). Not every game has it; stops if it is missing.

.PARAMETER Android
    Also publishes src/<Game>.Android as an .apk. Not every game has it; stops if it is missing.

.PARAMETER Project
    Path of the desktop .csproj. Only needed when src/ has more than one desktop game.

.PARAMETER SkipTests
    Skips the test run. Use only when the tests have just passed.

.EXAMPLE
    ./scripts/publish.ps1

.EXAMPLE
    ./scripts/publish.ps1 -Runtimes win-x64

.EXAMPLE
    ./scripts/publish.ps1 -Web -Android
#>
[CmdletBinding()]
param(
    [string[]] $Runtimes = @('win-x64', 'win-arm64', 'linux-x64', 'linux-arm64', 'osx-x64', 'osx-arm64'),
    [switch] $Web,
    [switch] $Android,
    [string] $Project,
    [switch] $SkipTests
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

# Native commands (dotnet) do not throw on failure: check the exit code after each one.
function Invoke-Step([string] $Description, [scriptblock] $Command) {
    Write-Host ""
    Write-Host "==> $Description" -ForegroundColor Cyan
    & $Command
    if ($LASTEXITCODE -ne 0) {
        throw "Failed: $Description (exit code $LASTEXITCODE)"
    }
}

# Guessing between two candidates could publish the wrong game, so anything but one stops.
function Get-Single([object[]] $Items, [string] $What) {
    if ($Items.Count -ne 1) {
        throw "Expected exactly one $What, found $($Items.Count): $($Items -join ', ')"
    }
    $Items[0]
}

# Text of a property in a .csproj, or $null when it is not there.
function Get-ProjectProperty([string] $Path, [string] $Name) {
    $node = ([xml] (Get-Content $Path -Raw)).SelectSingleNode("/Project/PropertyGroup/$Name")
    if ($node) { $node.InnerText.Trim() }
}

# Project of an extra platform, e.g. src/<Game>.Web/<Game>.Web.csproj.
function Get-PlatformProject([string] $Platform) {
    $path = Join-Path $root "src/$name.$Platform/$name.$Platform.csproj"
    if (-not (Test-Path $path)) {
        throw "This game has no $Platform version yet: $path not found."
    }
    $path
}

# README, LICENSE and font licenses that must travel with every package.
function Add-PackageDocuments([string] $Folder) {
    # docs/media is not in the package, so the README must load images and videos from GitHub.
    $readme = Get-Content (Join-Path $root 'README.md') -Raw -Encoding utf8
    if ($repository) {
        $readme = $readme.Replace('src="docs/media/', "src=`"https://raw.githubusercontent.com/$repository/main/docs/media/")
        $readme = $readme.Replace('href="docs/media/', "href=`"https://github.com/$repository/blob/main/docs/media/")
    }
    Set-Content (Join-Path $Folder 'README.md') $readme -NoNewline -Encoding utf8
    Copy-Item (Join-Path $root 'LICENSE') $Folder

    if ($fontLicenses) {
        $licenses = Join-Path $Folder 'licenses'
        New-Item -ItemType Directory -Path $licenses | Out-Null
        $fontLicenses | Copy-Item -Destination $licenses
    }
}

# Packs a folder as .tar.gz. Windows has no execute permission to copy, so it is written here:
# without it, Linux and macOS players would have to run chmod before the first launch.
function Compress-Tar([string] $Folder, [string] $Destination, [string[]] $Executables) {
    $top = [IO.Path]::GetFileName($Destination) -replace '\.tar\.gz$', ''
    $file = [IO.File]::Create($Destination)
    try {
        $gzip = [IO.Compression.GZipStream]::new($file, [IO.Compression.CompressionLevel]::Optimal)
        $tar = [Formats.Tar.TarWriter]::new($gzip)
        foreach ($item in Get-ChildItem $Folder -Recurse -File | Sort-Object FullName) {
            $relative = [IO.Path]::GetRelativePath($Folder, $item.FullName).Replace('\', '/')
            $entry = [Formats.Tar.PaxTarEntry]::new([Formats.Tar.TarEntryType]::RegularFile, "$top/$relative")
            $entry.ModificationTime = $item.LastWriteTimeUtc
            $entry.Mode = [IO.UnixFileMode] ($relative -in $Executables ? 0x1ED : 0x1A4) # 755 or 644
            $entry.DataStream = $item.OpenRead()
            try { $tar.WriteEntry($entry) } finally { $entry.DataStream.Dispose() }
        }
    }
    finally {
        # Closing from the inside out writes the end of each format.
        if (Get-Variable tar -Scope Local -ErrorAction Ignore) { $tar.Dispose() }
        if (Get-Variable gzip -Scope Local -ErrorAction Ignore) { $gzip.Dispose() }
        $file.Dispose()
    }
}

$root = Split-Path -Parent $PSScriptRoot
$src = Join-Path $root 'src'

# --- Which game is this? --------------------------------------------------------------------
if ($Project) {
    $Project = (Resolve-Path $Project).Path
}
else {
    $desktop = @(Get-ChildItem $src -Filter '*.csproj' -Recurse -Depth 1 | Where-Object {
        $_.BaseName -notmatch '\.(Web|Android)$' -and (Get-ProjectProperty $_.FullName 'OutputType') -in 'Exe', 'WinExe'
    } | ForEach-Object FullName)
    $Project = Get-Single $desktop 'desktop project in src/ (choose one with -Project)'
}
$name = (Get-ProjectProperty $Project 'AssemblyName') ?? [IO.Path]::GetFileNameWithoutExtension($Project)

$solution = Get-Single @(Get-ChildItem $root -File | Where-Object Extension -in '.sln', '.slnx' | ForEach-Object FullName) 'solution in the root folder'
$gameInfo = Get-Single @(Get-ChildItem $src -Filter 'GameInfo.cs' -Recurse -Depth 2 | ForEach-Object FullName) 'GameInfo.cs in src/'

# Checked before the slow steps, so a wrong switch fails at once.
$webProject = $Web ? (Get-PlatformProject 'Web') : $null
$androidProject = $Android ? (Get-PlatformProject 'Android') : $null

# "owner/name" from the origin remote (https or ssh).
$origin = git -C $root remote get-url origin 2>$null
$repository = $origin -match 'github\.com[:/](.+?)(\.git)?/?$' ? $Matches[1] : $null
if (-not $repository) {
    Write-Warning 'No GitHub remote named origin: images in the packaged README will not load.'
}

# The SIL Open Font License must travel with the fonts.
$sources = Get-ChildItem $src -Recurse -File | Where-Object FullName -notmatch '[\\/](bin|obj)[\\/]'
$fontLicenses = @($sources | Where-Object Name -like 'OFL*.txt')
if (-not $fontLicenses -and ($sources | Where-Object Extension -in '.ttf', '.otf')) {
    throw 'The game has fonts but no OFL*.txt license next to them.'
}

# --- 1. Version -----------------------------------------------------------------------------
$version = Get-ProjectProperty $Project 'Version'
if (-not $version) {
    throw "No <Version> found in $Project."
}

$menuVersion = Select-String -Path $gameInfo -Pattern 'Version\s*=\s*"v([^"]+)"' |
    ForEach-Object { $_.Matches[0].Groups[1].Value } | Select-Object -First 1
if ($menuVersion -ne $version) {
    throw "Version mismatch: csproj says $version but GameInfo.Version says v$menuVersion. Update both."
}

$outputRoot = Join-Path $root "artifacts/release/$version"
Write-Host "$name $version -> $outputRoot" -ForegroundColor Green

if (Test-Path $outputRoot) {
    Remove-Item $outputRoot -Recurse -Force
}
New-Item -ItemType Directory -Path $outputRoot | Out-Null

# --- 2. Tests -------------------------------------------------------------------------------
if (-not $SkipTests) {
    Invoke-Step 'Running tests (Release)' { dotnet test $solution -c Release --nologo }
}

# --- 3 and 4. Publish and pack each platform ------------------------------------------------
$packages = @()
foreach ($runtime in $Runtimes) {
    $publishDir = Join-Path $outputRoot "publish/$runtime"

    Invoke-Step "Publishing $runtime" {
        dotnet publish $Project -c Release -r $runtime --self-contained true -o $publishDir --nologo
    }
    Add-PackageDocuments $publishDir

    # Debug symbols and XML docs are for developers, not players.
    Get-ChildItem $publishDir -Include '*.pdb', "$name.xml" -Recurse | Remove-Item -Force

    $package = Join-Path $outputRoot "$name-$version-$runtime"
    if ($runtime -like 'win-*') {
        $package += '.zip'
        Compress-Archive -Path (Join-Path $publishDir '*') -DestinationPath $package
    }
    else {
        $package += '.tar.gz'
        Compress-Tar $publishDir $package @($name, 'createdump')
    }
    $packages += $package
}

if ($Web) {
    $publishDir = Join-Path $outputRoot 'publish/web'
    Invoke-Step 'Publishing web' { dotnet publish $webProject -c Release -o $publishDir --nologo }

    # Only wwwroot goes to the server; index.html must be at the root of the zip (itch.io).
    $site = Join-Path $publishDir 'wwwroot'
    Add-PackageDocuments $site
    $package = Join-Path $outputRoot "$name-$version-web.zip"
    Compress-Archive -Path (Join-Path $site '*') -DestinationPath $package
    $packages += $package
}

if ($Android) {
    $publishDir = Join-Path $outputRoot 'publish/android'
    Invoke-Step 'Publishing Android' {
        dotnet publish $androidProject -c Release -o $publishDir -p:AndroidPackageFormats=apk --nologo
    }

    # The build also leaves an unsigned .apk there, which phones refuse to install.
    $apk = Get-Single @(Get-ChildItem $publishDir -Filter '*-Signed.apk' | ForEach-Object FullName) 'signed .apk'
    $package = Join-Path $outputRoot "$name-$version-android.apk"
    Copy-Item $apk $package
    $packages += $package
}

# --- Summary --------------------------------------------------------------------------------
Write-Host ""
Write-Host "Packages ready (attach them to the GitHub release v$version):" -ForegroundColor Green
foreach ($package in $packages) {
    $hash = (Get-FileHash $package -Algorithm SHA256).Hash.ToLowerInvariant()
    $sizeMb = [math]::Round((Get-Item $package).Length / 1MB, 1)
    Write-Host ("  {0}  ({1} MB)" -f (Split-Path $package -Leaf), $sizeMb)
    Write-Host ("    sha256: {0}" -f $hash) -ForegroundColor DarkGray
}
