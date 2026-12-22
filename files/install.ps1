# Installs (or removes with -Uninstall) Object Select in Krita.
# Normal use: double-click Install.bat. Messages are in French if Windows is in French, otherwise in English.
# Keep this file in ASCII: PowerShell 5.1 misreads UTF-8 without a BOM.
#
#   - copy (default): the plugin is copied, the downloaded folder can be deleted afterwards.
#   - link (-Link, default in a git clone): the plugin folder is a junction to this one, handy for development.
# Krita can also import the release zip by itself (see README.md): same result as the copy.
# The *Dir and KritaRc parameters are for tests (installing into a throwaway folder).
param(
    [switch]$Link,
    [switch]$Copy,
    [switch]$Uninstall,
    [switch]$Silent,
    [switch]$NoAppCheck,  # tests only
    [string]$Lang = (Get-UICulture).TwoLetterISOLanguageName,
    [string]$PykritaDir = (Join-Path $env:APPDATA 'krita\pykrita'),
    [string]$ActionsDir = (Join-Path (Split-Path $PykritaDir) 'actions'),
    [string]$KritaRc = (Join-Path $env:LOCALAPPDATA 'kritarc')
)
$ErrorActionPreference = 'Stop'
$ProgressPreference = 'SilentlyContinue'  # makes downloads much faster in PowerShell 5.1
$root = $PSScriptRoot
$marker = '.installed_by_object_select'
if (-not $Link -and -not $Copy) { $Link = Test-Path -LiteralPath (Join-Path $root '.git') }

$source = Join-Path $root 'krita_plugin\object_select'
$dest = Join-Path $PykritaDir 'object_select'
$desktopDest = Join-Path $PykritaDir 'object_select.desktop'
$actionDest = Join-Path $ActionsDir 'object_select.action'  # default shortcuts

function T($en, $fr) { if ($Lang -eq 'fr') { $fr } else { $en } }
function Write-Ok($text) { Write-Host "  [OK] $text" -ForegroundColor Green }
function Write-Note($text) { Write-Host "  [!]  $text" -ForegroundColor Yellow }

# --------------------------------------------------------------------------- Krita

function Wait-KritaClosed {
    if ($NoAppCheck) { return }
    # Krita rewrites its settings when it closes, and locks the libraries it has loaded.
    while (Get-Process 'krita' -ErrorAction SilentlyContinue) {
        if ($Silent) { throw (T 'Close Krita, then try again.' 'Ferme Krita, puis relance.') }
        Write-Note (T 'Save your work and close Krita.' 'Enregistre ton travail et ferme Krita.')
        Read-Host (T '       Press Enter when done' '       Appuie sur Entree quand c''est fait') | Out-Null
    }
}

function Find-KritaDirs {
    $paths = @("$env:ProgramFiles\Krita (x64)\bin\krita.exe", "$env:LOCALAPPDATA\Programs\Krita (x64)\bin\krita.exe")
    $shell = New-Object -ComObject WScript.Shell
    foreach ($menu in 'CommonPrograms', 'Programs') {
        $dir = [Environment]::GetFolderPath($menu)
        if (-not $dir) { continue }
        $paths += Get-ChildItem -LiteralPath $dir -Recurse -Filter 'Krita*.lnk' -ErrorAction SilentlyContinue |
            ForEach-Object { $shell.CreateShortcut($_.FullName).TargetPath }
    }
    $steam = (Get-ItemProperty 'HKCU:\Software\Valve\Steam' -ErrorAction SilentlyContinue).SteamPath
    if ($steam) {
        $libraries = @($steam)
        $vdf = Join-Path $steam 'steamapps\libraryfolders.vdf'
        if (Test-Path -LiteralPath $vdf) {
            $libraries += [regex]::Matches((Get-Content -LiteralPath $vdf -Raw), '"path"\s+"([^"]+)"') |
                ForEach-Object { $_.Groups[1].Value -replace '\\\\', '\' }
        }
        $paths += $libraries | ForEach-Object { "$_\steamapps\common\Krita\krita\bin\krita.exe" }
    }
    $paths | Where-Object { $_ -match 'krita\.exe$' -and (Test-Path -LiteralPath $_) } | Split-Path | Select-Object -Unique
}

function Get-KritaProblem($kritaDir, $expected) {
    # Why the plugin cannot work in this Krita, or nothing. Krita 6 has the same Python as 5.3, but PyQt6 instead of PyQt5.
    $version = (Get-Item -LiteralPath (Join-Path $kritaDir 'krita.exe')).VersionInfo
    if ($version.FileMajorPart -ge 6) { return "Krita $($version.FileMajorPart).$($version.FileMinorPart)" }
    # The libraries only load in the Python version they were built for: python313.dll -> cp313.
    $dll = Get-ChildItem -LiteralPath $kritaDir -Filter 'python3*.dll' |
        Where-Object { $_.BaseName -match '^python3\d+$' } | Select-Object -First 1
    if ($dll -and ($dll.BaseName -replace 'python', 'cp') -ne $expected) { return $dll.BaseName }
}

function Test-KritaVersion($kritaDirs, $expected) {
    # Several versions can be installed: one that works is enough.
    $problems = @(foreach ($dir in $kritaDirs) {
        $problem = Get-KritaProblem $dir $expected
        if (-not $problem) { return }
        $problem
    })
    if ($problems) {
        throw (T "This version of Krita is not supported ($($problems[0])). Object Select needs Krita 5.3." `
            "Cette version de Krita n'est pas prise en charge ($($problems[0])). Object Select demande Krita 5.3.")
    }
}

function Set-KritaPlugin([bool]$enabled) {
    # Same as ticking Object Select in the Python Plugin Manager. Latin-1 keeps every other byte unchanged.
    $latin1 = [Text.Encoding]::GetEncoding(28591)
    $text = if (Test-Path -LiteralPath $KritaRc) { [IO.File]::ReadAllText($KritaRc, $latin1) } else { '' }
    if (-not $enabled -and -not $text) { return }
    $nl = if ($text -match "`r`n" -or -not $text) { "`r`n" } else { "`n" }
    $new = [regex]::Replace($text, '(?m)^enable_object_select=.*(\r?\n|\z)', '')
    if ($enabled) {
        $section = [regex]::Match($new, '(?m)^\[python\][ \t]*\r?(\n|\z)')
        if ($section.Success) {
            $lead = if ($section.Value.EndsWith("`n")) { '' } else { $nl }
            $new = $new.Insert($section.Index + $section.Length, "${lead}enable_object_select=true$nl")
        } else {
            if ($new) { $new = $new.TrimEnd() + $nl + $nl }
            $new += "[python]${nl}enable_object_select=true$nl"
        }
    }
    if ($new -ceq $text) { return }
    if ($text) { [IO.File]::WriteAllText("$KritaRc.object_select.bak", $text, $latin1) }
    New-Item -ItemType Directory -Force (Split-Path $KritaRc) | Out-Null
    [IO.File]::WriteAllText($KritaRc, $new, $latin1)
}

# --------------------------------------------------------------------------- files

function Remove-Previous {
    if (-not (Test-Path -LiteralPath $dest)) { return }
    $item = Get-Item -LiteralPath $dest -Force
    if ($item.LinkType) { $item.Delete(); return }  # the link only, never its target
    if (Test-Path -LiteralPath (Join-Path $dest $marker)) { Remove-Item -LiteralPath $dest -Recurse -Force; return }
    # Not ours (installed by hand): set it aside instead of deleting it.
    $backup = "$dest.old-$(Get-Date -Format 'yyyyMMdd-HHmmss')"
    Move-Item -LiteralPath $dest $backup
    Write-Note (T "The previous version was kept here, you can delete it: $backup" `
        "L'ancienne version est gardee ici, tu peux la supprimer : $backup")
}

function Get-VendorFile($file) {
    $path = Join-Path $root "vendor\$($file.name)"
    if (-not (Test-Path -LiteralPath $path)) {
        Write-Host (T "  Downloading $($file.name)..." "  Telechargement de $($file.name)...")
        New-Item -ItemType Directory -Force (Split-Path $path) | Out-Null
        [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
        Invoke-WebRequest -Uri $file.url -OutFile "$path.part" -UseBasicParsing
        Move-Item -LiteralPath "$path.part" $path -Force
    }
    if ((Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash -ne $file.sha256) {
        throw (T "This file is damaged. Delete it, then try again: $path" `
            "Ce fichier est abime. Supprime-le, puis relance : $path")
    }
    $path
}

function Install-Dependencies($files) {
    Add-Type -AssemblyName System.IO.Compression.FileSystem
    $libs = Join-Path $source 'libs'
    $models = Join-Path $source 'models'
    foreach ($dir in $libs, $models) {
        if (Test-Path -LiteralPath $dir) { Remove-Item -LiteralPath $dir -Recurse -Force }
        New-Item -ItemType Directory $dir | Out-Null
    }
    foreach ($path in $files) {
        if ($path -like '*.whl') { [IO.Compression.ZipFile]::ExtractToDirectory($path, $libs) }  # a wheel is a zip
        else { Copy-Item -LiteralPath $path -Destination $models }
    }
}

# --------------------------------------------------------------------------- steps

function Invoke-Install {
    $vendor = Join-Path $root 'vendor.json'
    if (-not (Test-Path -LiteralPath $source) -or -not (Test-Path -LiteralPath $vendor)) {
        throw (T 'Missing files. Extract the whole zip (right-click > Extract All), then run Install.bat again.' `
            'Fichiers manquants. Decompresse tout le zip (clic droit > Extraire tout), puis relance Install.bat.')
    }
    $vendor = Get-Content -LiteralPath $vendor -Raw | ConvertFrom-Json
    $kritaDirs = @(Find-KritaDirs)
    Test-KritaVersion $kritaDirs $vendor.python
    Wait-KritaClosed
    # Included in the release zip, missing in a new git clone. The last file tells whether they are complete.
    if (-not (Test-Path -LiteralPath (Join-Path $source "models\$($vendor.files[-1].name)"))) {
        Install-Dependencies @($vendor.files | ForEach-Object { Get-VendorFile $_ })
    }

    New-Item -ItemType Directory -Force $PykritaDir | Out-Null
    Remove-Previous
    if ($Link) {
        New-Item -ItemType Junction -Path $dest -Target $source | Out-Null
    } else {
        New-Item -ItemType Directory $dest | Out-Null
        New-Item -ItemType File (Join-Path $dest $marker) | Out-Null  # first: an interrupted copy can be replaced
        Get-ChildItem -LiteralPath $source -Force | Where-Object { $_.Name -ne '__pycache__' } |
            Copy-Item -Destination $dest -Recurse -Force
    }
    Copy-Item -LiteralPath (Join-Path $root 'krita_plugin\object_select.desktop') $desktopDest -Force
    New-Item -ItemType Directory -Force $ActionsDir | Out-Null
    Copy-Item -LiteralPath (Join-Path $root 'krita_plugin\object_select.action') $actionDest -Force
    Set-KritaPlugin $true
    Write-Ok (T 'Plugin installed and enabled' 'Plugin installe et active')
    if (-not $kritaDirs) { Write-Note (T 'Krita not found in its usual location. The plugin was installed anyway.' `
        'Krita introuvable a son emplacement habituel. Le plugin est installe quand meme.') }

    Write-Host ''
    Write-Host (T 'All set! In Krita: draw a selection, then Tools > Scripts > Object Select.' `
        'C''est pret ! Dans Krita : trace une selection, puis Outils > Scripts > Object Select.') -ForegroundColor Cyan
}

function Invoke-Uninstall {
    Wait-KritaClosed
    Remove-Previous
    foreach ($file in $desktopDest, $actionDest) {
        if (Test-Path -LiteralPath $file) { Remove-Item -LiteralPath $file -Force }
    }
    Set-KritaPlugin $false
    Write-Ok (T 'Object Select is uninstalled.' 'Object Select est desinstalle.')
}

Write-Host ''
Write-Host '=== Object Select ===' -ForegroundColor Cyan
try {
    if ($Uninstall) { Invoke-Uninstall } else { Invoke-Install }
} catch {
    Write-Host ''
    Write-Host "  $(T 'ERROR' 'ERREUR') : $($_.Exception.Message)" -ForegroundColor Red
    exit 1
}
