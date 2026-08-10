# Maestro Open - instalador para Windows
#
# Uso:
#   irm https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.ps1 | iex
# ou, dentro de um clone:
#   .\instalar.ps1
#
# Nao precisa de administrador: instala na pasta do usuario.
# Nao instala nada alem do proprio Maestro Open.

$ErrorActionPreference = 'Stop'

$Repo    = 'EzLeone-py/maestro-open'
$Destino = if ($env:MAESTRO_OPEN_HOME) { $env:MAESTRO_OPEN_HOME } else { Join-Path $HOME '.maestro-open' }
$Lib     = Join-Path $Destino 'lib'
$Bin     = if ($env:MAESTRO_OPEN_BIN) { $env:MAESTRO_OPEN_BIN } else { Join-Path $env:LOCALAPPDATA 'Programs\maestro-open' }

function Passo($t) { Write-Host "==> " -ForegroundColor DarkYellow -NoNewline; Write-Host $t }
function Nota($t)  { Write-Host "    $t" -ForegroundColor DarkGray }
function Erro($t)  { Write-Host "`n[erro] " -ForegroundColor Red -NoNewline; Write-Host $t }

# ---------------------------------------------------------------- Python
# Mensagem que ENSINA. Dizer so "nao encontrei" faz a pessoa desistir.
function Achar-Python {
    $velho = $null
    # O one-liner nao usa NENHUMA aspa por dentro de proposito: o PowerShell
    # remonta a linha de comando antes de entregar ao .exe, e aspa interna
    # chega quebrada do outro lado. Imprimir dois numeros separados por espaco
    # evita o problema inteiro.
    $sonda = 'import sys;print(sys.version_info[0], sys.version_info[1], sys.version_info[2])'
    foreach ($cmd in @('python', 'python3', 'py')) {
        if (-not (Get-Command $cmd -ErrorAction SilentlyContinue)) { continue }
        # No Windows, "python" sem instalar abre a Store e sai 9009. Ignorar.
        $v = & $cmd -c $sonda 2>$null
        if ($LASTEXITCODE -ne 0 -or -not $v) { continue }
        $n = $v.Trim() -split '\s+'
        if ([int]$n[0] -gt 3 -or ([int]$n[0] -eq 3 -and [int]$n[1] -ge 9)) {
            return @{ cmd = $cmd; versao = ($n -join '.') }
        }
        $velho = $n -join '.'
    }
    return @{ cmd = $null; velho = $velho }
}

$py = Achar-Python
if (-not $py.cmd) {
    Erro "Preciso de Python 3.9 ou mais novo, e nao achei."
    if ($py.velho) { Nota "Achei o Python $($py.velho), que e antigo demais." }
    Write-Host ""
    Write-Host "  O caminho mais curto no Windows:"
    Write-Host "      winget install Python.Python.3.12" -ForegroundColor DarkYellow
    Write-Host ""
    Nota "Ou baixe em https://www.python.org/downloads/windows/"
    Nota "Na tela do instalador, marque 'Add python.exe to PATH'."
    Nota "Depois, abra um PowerShell NOVO e rode este instalador de novo."
    exit 1
}
Passo "Python: $($py.versao) ($($py.cmd))"

# ---------------------------------------------------------------- fonte
$temp = $null
$aqui = if ($PSScriptRoot) { $PSScriptRoot } else { $null }

if ($aqui -and (Test-Path (Join-Path $aqui 'src\maestro_open'))) {
    $fonte = Join-Path $aqui 'src\maestro_open'
    Passo "Instalando deste clone"
} else {
    Passo "Baixando o Maestro Open"
    $temp = Join-Path ([System.IO.Path]::GetTempPath()) ("maestro-" + [guid]::NewGuid().ToString('N').Substring(0,8))
    New-Item -ItemType Directory -Path $temp -Force | Out-Null
    $zip = Join-Path $temp 'm.zip'
    # TLS 1.2 explicito: PowerShell 5.1 ainda negocia TLS 1.0 por padrao em
    # maquina nao atualizada, e o GitHub recusa.
    [Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
    Invoke-WebRequest -Uri "https://codeload.github.com/$Repo/zip/refs/heads/main" -OutFile $zip -UseBasicParsing
    Expand-Archive -Path $zip -DestinationPath $temp -Force
    $fonte = Join-Path $temp 'maestro-open-main\src\maestro_open'
    if (-not (Test-Path $fonte)) { Erro "O pacote baixado veio sem src\maestro_open."; exit 1 }
}

# ---------------------------------------------------------------- instalar
Passo "Copiando para $Lib"
New-Item -ItemType Directory -Path $Lib, $Bin -Force | Out-Null
$alvo = Join-Path $Lib 'maestro_open'
if (Test-Path $alvo) { Remove-Item $alvo -Recurse -Force }
Copy-Item $fonte $alvo -Recurse -Force
Get-ChildItem $alvo -Recurse -Directory -Filter '__pycache__' -ErrorAction SilentlyContinue |
    Remove-Item -Recurse -Force -ErrorAction SilentlyContinue

Passo "Criando o comando em $Bin\maestro.cmd"
$atalho = @"
@echo off
rem Gerado pelo instalador do Maestro Open. Pode apagar para desinstalar.
set "PYTHONPATH=$Lib;%PYTHONPATH%"
"$($py.cmd)" -m maestro_open.cli %*
"@
[System.IO.File]::WriteAllText((Join-Path $Bin 'maestro.cmd'), $atalho, [System.Text.UTF8Encoding]::new($false))

if ($temp) { Remove-Item $temp -Recurse -Force -ErrorAction SilentlyContinue }

# ---------------------------------------------------------------- conferir
$saida = & (Join-Path $Bin 'maestro.cmd') --versao 2>&1
if ($LASTEXITCODE -ne 0) {
    Erro "Instalei, mas o comando nao rodou. Isso nao deveria acontecer."
    Nota "Conte o que aconteceu em https://github.com/$Repo/issues"
    Write-Host $saida
    exit 1
}

Write-Host ""
Write-Host "Pronto. " -ForegroundColor Green -NoNewline; Write-Host $saida
Write-Host ""

$noPath = ($env:PATH -split ';') -contains $Bin
if (-not $noPath) {
    Write-Host "  Falta um passo: " -ForegroundColor DarkYellow -NoNewline
    Write-Host "$Bin nao esta no seu PATH."
    Write-Host ""
    Write-Host "      [Environment]::SetEnvironmentVariable('PATH', `$env:PATH + ';$Bin', 'User')" -ForegroundColor DarkYellow
    Write-Host ""
    Nota "Depois disso, abra um PowerShell NOVO."
    Write-Host ""
}

Write-Host "  Comece por:"
Write-Host "      maestro censo" -ForegroundColor DarkYellow -NoNewline; Write-Host "    ve o que voce ja tem"
Write-Host "      maestro rotas" -ForegroundColor DarkYellow -NoNewline; Write-Host "    monta o mapa pedido -> skill"
Write-Host ""
Nota "Nada disso manda dado pela rede. O registro fica em $Destino"
