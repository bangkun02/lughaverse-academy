<#
.SYNOPSIS
  Menyalin seluruh aplikasi Lughaverse Academy (kode + soal) ke repository GitHub baru.

.DESCRIPTION
  Yang disalin: semua file yang sudah di-commit (kode, content/ berisi soal, docs/, supabase/, tests/).
  Yang TIDAK disalin ke GitHub: .streamlit/secrets.toml (kunci rahasia) dan assets/ (media buku).
  Dengan -SalinMedia, folder assets/ ikut disalin ke folder baru di komputer ini (tetap tidak ke GitHub),
  supaya bisa diunggah ke Supabase baru dengan scripts/upload_media.py.

  Panduan lengkap: docs/panduan-transfer.md

.PARAMETER RepoBaru
  Alamat repository GitHub baru yang MASIH KOSONG, misalnya https://github.com/akun/nama-baru.git

.PARAMETER FolderBaru
  Folder tujuan di komputer ini. Default: folder bernama sama dengan repository baru,
  di sebelah folder proyek ini.

.PARAMETER TanpaRiwayat
  Mulai dengan riwayat commit baru (1 commit). Tanpa ini, riwayat perubahan lama ikut disalin.

.PARAMETER SalinMedia
  Ikut menyalin folder assets/ (media buku, +-89 MB) ke folder baru.

.PARAMETER TanpaPush
  Hanya menyiapkan folder baru, belum mengunggah ke GitHub.

.PARAMETER Paksa
  Tetap jalan walaupun masih ada perubahan yang belum di-commit (perubahan itu TIDAK ikut tersalin).

.EXAMPLE
  powershell -ExecutionPolicy Bypass -File scripts\salin_ke_github_baru.ps1 -RepoBaru https://github.com/akun/lughaverse-baru.git -SalinMedia
#>
param(
    [Parameter(Mandatory = $true)][string]$RepoBaru,
    [string]$FolderBaru,
    [switch]$TanpaRiwayat,
    [switch]$SalinMedia,
    [switch]$TanpaPush,
    [switch]$Paksa
)

$ErrorActionPreference = 'Stop'
$Asal = Split-Path -Parent $PSScriptRoot

function Stop-Salin([string]$Pesan) {
    Write-Host ""
    Write-Host "GAGAL: $Pesan" -ForegroundColor Red
    exit 1
}

function Invoke-Git([string]$Folder, [string[]]$Perintah) {
    & git -C $Folder @Perintah
    if ($LASTEXITCODE -ne 0) { Stop-Salin "perintah 'git $($Perintah -join ' ')' gagal (lihat pesan di atas)." }
}

function Write-Langkah([string]$Pesan) { Write-Host ""; Write-Host "==> $Pesan" -ForegroundColor Cyan }

# ------------------------------------------------------------------ 1. pemeriksaan awal
Write-Langkah "Memeriksa proyek asal: $Asal"
if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
    Stop-Salin "Git belum terpasang. Pasang dari https://git-scm.com lalu buka ulang PowerShell."
}
& git -C $Asal rev-parse --is-inside-work-tree *> $null
if ($LASTEXITCODE -ne 0) { Stop-Salin "folder $Asal bukan repository git." }

$Cabang = (& git -C $Asal rev-parse --abbrev-ref HEAD).Trim()
$BelumCommit = & git -C $Asal status --porcelain
if ($BelumCommit -and -not $Paksa) {
    Write-Host ($BelumCommit -join "`n")
    Stop-Salin ("masih ada perubahan yang belum di-commit (daftar di atas). Perubahan itu tidak akan ikut tersalin. " +
                "Commit dulu, atau jalankan ulang dengan -Paksa jika memang tidak perlu ikut.")
}

$Rahasia = & git -C $Asal ls-files | Where-Object { $_ -match '(^|/)(secrets[^/]*|\.env[^/]*)$' -and $_ -notmatch 'secrets\.toml\.example$' }
if ($Rahasia) {
    Stop-Salin ("file rahasia ikut tercatat di git: $($Rahasia -join ', '). " +
                "Hapus dari git dulu (git rm --cached <file>) agar kunci tidak ikut ke GitHub baru.")
}

if ($RepoBaru -notmatch '^(https://|git@|file://|[A-Za-z]:\\|/)') {
    Stop-Salin "alamat repository tidak dikenali: $RepoBaru (contoh: https://github.com/akun/nama-baru.git)"
}
$NamaRepo = ($RepoBaru.TrimEnd('/') -split '[/\\:]')[-1] -replace '\.git$', ''
if (-not $FolderBaru) { $FolderBaru = Join-Path (Split-Path -Parent $Asal) $NamaRepo }
$FolderBaru = [System.IO.Path]::GetFullPath($FolderBaru)
if ($FolderBaru.TrimEnd('\') -ieq $Asal.TrimEnd('\')) { Stop-Salin "folder tujuan tidak boleh sama dengan folder asal." }
if ((Test-Path $FolderBaru) -and (Get-ChildItem -Force $FolderBaru | Select-Object -First 1)) {
    Stop-Salin "folder tujuan $FolderBaru sudah ada dan tidak kosong. Pilih folder lain dengan -FolderBaru."
}

Write-Host "Cabang        : $Cabang"
Write-Host "Repository baru: $RepoBaru"
Write-Host "Folder baru   : $FolderBaru"
Write-Host ("Riwayat commit: " + $(if ($TanpaRiwayat) { "baru (1 commit)" } else { "ikut disalin" }))

# ------------------------------------------------------------------ 2. salin kode dan soal
if ($TanpaRiwayat) {
    Write-Langkah "Menyalin isi commit terakhir (tanpa riwayat)"
    New-Item -ItemType Directory -Force $FolderBaru | Out-Null
    $Zip = Join-Path ([System.IO.Path]::GetTempPath()) ("lughaverse_" + [guid]::NewGuid().ToString('N') + ".zip")
    Invoke-Git $Asal @('archive', '--format=zip', '-o', $Zip, 'HEAD')
    Expand-Archive -Path $Zip -DestinationPath $FolderBaru
    Remove-Item $Zip
    Invoke-Git $FolderBaru @('init', '-q')
    Invoke-Git $FolderBaru @('checkout', '-q', '-b', $Cabang)
    # Pakai nama/email penulis commit yang sama dengan proyek asal (jika sudah diatur di sana).
    foreach ($Kunci in @('user.name', 'user.email')) {
        $Nilai = & git -C $Asal config $Kunci
        if ($Nilai) { Invoke-Git $FolderBaru @('config', $Kunci, $Nilai.Trim()) }
    }
    Invoke-Git $FolderBaru @('add', '-A')
    & git -C $FolderBaru commit -q -m "Salinan awal Lughaverse Academy"
    if ($LASTEXITCODE -ne 0) {
        Stop-Salin ("commit gagal. Jika diminta nama/email, jalankan dulu: " +
                    "git config --global user.name ""Nama Anda""  dan  git config --global user.email ""email@anda""")
    }
    Invoke-Git $FolderBaru @('remote', 'add', 'origin', $RepoBaru)
}
else {
    Write-Langkah "Menyalin repository beserta riwayatnya"
    Invoke-Git (Split-Path -Parent $FolderBaru) @('clone', '-q', '--branch', $Cabang, '--single-branch', $Asal, $FolderBaru)
    Invoke-Git $FolderBaru @('remote', 'set-url', 'origin', $RepoBaru)
}
$Jumlah = (& git -C $FolderBaru ls-files | Measure-Object).Count
$Soal = (& git -C $FolderBaru ls-files content | Measure-Object).Count
Write-Host "Tersalin $Jumlah file, termasuk $Soal file soal/materi di content/."

# ------------------------------------------------------------------ 3. file lokal (tidak ke GitHub)
$Contoh = Join-Path $FolderBaru ".streamlit\secrets.toml.example"
$SecretsBaru = Join-Path $FolderBaru ".streamlit\secrets.toml"
if ((Test-Path $Contoh) -and -not (Test-Path $SecretsBaru)) {
    Copy-Item $Contoh $SecretsBaru
    Write-Host "Dibuat .streamlit\secrets.toml (masih kosong) untuk diisi kunci Supabase BARU. File ini tidak ke GitHub."
}

if ($SalinMedia) {
    $MediaAsal = Join-Path $Asal "assets"
    if (Test-Path $MediaAsal) {
        Write-Langkah "Menyalin media buku (assets/) ke folder baru"
        Copy-Item -Recurse $MediaAsal (Join-Path $FolderBaru "assets")
        $Media = (Get-ChildItem -Recurse -File (Join-Path $FolderBaru "assets") | Measure-Object).Count
        Write-Host "Tersalin $Media file media. Folder ini tetap tidak ikut ke GitHub (.gitignore)."
    }
    else {
        Write-Host "Folder assets/ tidak ditemukan di proyek asal; media dilewati." -ForegroundColor Yellow
    }
}

# ------------------------------------------------------------------ 4. unggah ke GitHub baru
if ($TanpaPush) {
    Write-Langkah "Selesai disiapkan (belum diunggah). Untuk mengunggah nanti:"
    Write-Host "  git -C ""$FolderBaru"" push -u origin $Cabang"
}
else {
    Write-Langkah "Mengunggah ke $RepoBaru (jika diminta, login ke akun GitHub pemilik repository baru)"
    & git -C $FolderBaru push -u origin $Cabang
    if ($LASTEXITCODE -ne 0) {
        Stop-Salin ("unggah gagal. Pastikan repository baru sudah dibuat, MASIH KOSONG (tanpa README), " +
                    "dan Anda login dengan akun yang punya akses. Folder baru sudah siap di $FolderBaru; " +
                    "ulangi dengan: git -C ""$FolderBaru"" push -u origin $Cabang")
    }
}

Write-Langkah "Berhasil. Lanjutkan langkah 3 dst. di docs\panduan-transfer.md:"
Write-Host "  - Buat proyek Supabase baru dan jalankan supabase\schema.sql"
Write-Host "  - Isi $SecretsBaru dengan kunci Supabase baru"
Write-Host "  - Unggah media: cd ""$FolderBaru"" lalu  py -3.13 scripts\upload_media.py"
Write-Host "  - Buat aplikasi baru di share.streamlit.io dari repository baru"
