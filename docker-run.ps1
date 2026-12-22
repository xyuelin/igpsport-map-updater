param(
    [Parameter(Mandatory = $true, Position = 0)]
    [string] $BinaviDir,

    [string] $Image = "binavi-map-compiler"
)

$ErrorActionPreference = "Stop"

if (-not (Test-Path -LiteralPath $BinaviDir -PathType Container)) {
    throw "BiNavi package directory not found: $BinaviDir"
}

foreach ($dir in @("download", "tmp", "output", "packages")) {
    New-Item -ItemType Directory -Force -Path $dir | Out-Null
}

$binaviFull = (Resolve-Path -LiteralPath $BinaviDir).Path
$root = (Get-Location).Path
$javaTmp = if ($env:JAVA_TMP_DIR) { $env:JAVA_TMP_DIR } else { "/work/tmp" }

docker run --rm `
    -e "JAVA_TMP_DIR=$javaTmp" `
    -e "JAVA_XMS=$env:JAVA_XMS" `
    -e "JAVA_XMX=$env:JAVA_XMX" `
    -v "${binaviFull}:/work/input" `
    -v "${root}/download:/work/download" `
    -v "${root}/tmp:/work/tmp" `
    -v "${root}/output:/work/output" `
    -v "${root}/packages:/work/packages" `
    $Image uv run python build_binavi_package.py /work/input
