$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$upbgeVersion = "0.50"
$upbgeUrl = "https://github.com/UPBGE/upbge/releases/download/v0.50/upbge-0.50-windows-x64.7z"
$upbgeSha256 = "C59198CBE361AFA9D78F515751D2A34F3DF236F137393111FD8CC4B43E1DCE71"
$sevenZipUrl = "https://github.com/ip7z/7zip/releases/download/26.04/7zr.exe"
$sevenZipSha256 = "256FECA8E274E5DA655E2A284FABAFD9F554365EB164862089DACD4E8276D282"
$cacheDir = Join-Path $env:LOCALAPPDATA "UPBGE-Setup\cache"
$installRoot = Join-Path $env:LOCALAPPDATA "Programs\UPBGE"
$installDir = Join-Path $installRoot "0.50-c59198cbe361\upbge-0.50-windows-x64"
$archivePath = Join-Path $cacheDir "upbge-0.50-windows-x64.7z"
$extractorPath = Join-Path $cacheDir "7zr-26.04.exe"

function Get-VerifiedFile($Path, $Url, $ExpectedHash, $Description) {
    if (Test-Path -LiteralPath $Path -PathType Leaf) {
        $actualHash = (Get-FileHash -LiteralPath $Path -Algorithm SHA256).Hash
        if ($actualHash -eq $ExpectedHash) {
            Write-Host "$Description already downloaded and verified."
            return
        }

        Remove-Item -LiteralPath $Path -Force
    }

    $partialPath = "$Path.download"
    if (Test-Path -LiteralPath $partialPath) {
        Remove-Item -LiteralPath $partialPath -Force
    }

    Write-Host "Downloading $Description..."
    Invoke-WebRequest -Uri $Url -OutFile $partialPath -UseBasicParsing
    $actualHash = (Get-FileHash -LiteralPath $partialPath -Algorithm SHA256).Hash
    if ($actualHash -ne $ExpectedHash) {
        Remove-Item -LiteralPath $partialPath -Force
        throw "$Description checksum mismatch. Expected $ExpectedHash, got $actualHash."
    }

    Move-Item -LiteralPath $partialPath -Destination $Path
    Write-Host "$Description downloaded and verified."
}

try {
    if (-not [Environment]::Is64BitOperatingSystem) {
        throw "UPBGE 0.50 Windows x64 requires a 64-bit version of Windows."
    }

    $installedPlayer = Join-Path $installDir "blenderplayer.exe"
    if (Test-Path -LiteralPath $installedPlayer -PathType Leaf) {
        Write-Host "UPBGE $upbgeVersion is already installed."
        exit 0
    }

    New-Item -ItemType Directory -Path $cacheDir -Force | Out-Null
    New-Item -ItemType Directory -Path $installRoot -Force | Out-Null

    Get-VerifiedFile $extractorPath $sevenZipUrl $sevenZipSha256 "7-Zip extractor"
    Get-VerifiedFile $archivePath $upbgeUrl $upbgeSha256 "UPBGE $upbgeVersion (about 280 MB)"

    $probe = & $extractorPath "t" $archivePath 2>&1
    if ($LASTEXITCODE -ne 0) {
        throw "The UPBGE archive failed its integrity test: $probe"
    }

    $stagingDir = Join-Path $cacheDir ("extract-" + [Guid]::NewGuid().ToString("N"))
    New-Item -ItemType Directory -Path $stagingDir | Out-Null
    try {
        Write-Host "Extracting UPBGE $upbgeVersion..."
        & $extractorPath "x" "-y" "-o$stagingDir" $archivePath
        if ($LASTEXITCODE -ne 0) {
            throw "UPBGE extraction failed with exit code $LASTEXITCODE."
        }

        $extractedDir = Join-Path $stagingDir "upbge-0.50-windows-x64"
        $extractedPlayer = Join-Path $extractedDir "blenderplayer.exe"
        $extractedBlender = Join-Path $extractedDir "blender.exe"
        if (-not (Test-Path -LiteralPath $extractedPlayer -PathType Leaf) -or
            -not (Test-Path -LiteralPath $extractedBlender -PathType Leaf)) {
            throw "The UPBGE archive did not contain both blender.exe and blenderplayer.exe."
        }

        if (Test-Path -LiteralPath $installDir) {
            $backupDir = "$installDir.incomplete-$(Get-Date -Format yyyyMMddHHmmss)"
            Move-Item -LiteralPath $installDir -Destination $backupDir
        }

        New-Item -ItemType Directory -Path (Split-Path $installDir -Parent) -Force | Out-Null
        Move-Item -LiteralPath $extractedDir -Destination $installDir
    }
    finally {
        if (Test-Path -LiteralPath $stagingDir) {
            Remove-Item -LiteralPath $stagingDir -Recurse -Force
        }
    }

    Write-Host "UPBGE $upbgeVersion installed successfully:"
    Write-Host $installDir
    exit 0
}
catch {
    Write-Error $_
    exit 1
}
