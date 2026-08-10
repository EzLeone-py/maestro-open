#!/bin/sh
# Maestro Open — instalador para macOS e Linux
#
# Uso:
#   curl -fsSL https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.sh | sh
# ou, dentro de um clone:
#   ./instalar.sh
#
# POSIX sh de proposito, nao bash: em macOS o bash e antigo e em containers
# minimos ele nem existe. Nao instala nada alem do proprio Maestro Open.

set -eu

REPO="EzLeone-py/maestro-open"
DESTINO="${MAESTRO_OPEN_HOME:-$HOME/.maestro-open}"
LIB="$DESTINO/lib"
BIN="${MAESTRO_OPEN_BIN:-$HOME/.local/bin}"

L="\033[38;5;208m"   # laranja
C="\033[90m"         # cinza
V="\033[92m"         # verde
X="\033[0m"

diga()  { printf "%b\n" "$1"; }
passo() { diga "${L}==>${X} $1"; }
nota()  { diga "${C}    $1${X}"; }
erro()  { diga "\n\033[91m[erro]${X} $1"; }

# ---------------------------------------------------------------- Python
# Mensagem que ENSINA. Instalador que so diz "python nao encontrado" faz a
# pessoa desistir; ela nao sabe qual comando rodar no sistema dela.
achar_python() {
  for cmd in python3 python; do
    if command -v "$cmd" >/dev/null 2>&1; then
      if "$cmd" -c 'import sys; raise SystemExit(0 if sys.version_info >= (3, 9) else 1)' 2>/dev/null; then
        printf "%s" "$cmd"
        return 0
      fi
      VELHO=$("$cmd" -c 'import sys; print(".".join(map(str, sys.version_info[:3])))' 2>/dev/null || echo "?")
    fi
  done
  return 1
}

if ! PY=$(achar_python); then
  erro "Preciso de Python 3.9 ou mais novo, e nao achei."
  if [ "${VELHO:-}" != "" ]; then
    nota "Achei o Python ${VELHO}, que e antigo demais."
  fi
  echo ""
  case "$(uname -s)" in
    Darwin)
      diga "  No macOS, o caminho mais curto:"
      diga "      ${L}brew install python${X}"
      nota "Sem o Homebrew? Baixe em https://www.python.org/downloads/macos/" ;;
    Linux)
      if command -v apt >/dev/null 2>&1; then
        diga "  No seu sistema (apt):"
        diga "      ${L}sudo apt update && sudo apt install -y python3${X}"
      elif command -v dnf >/dev/null 2>&1; then
        diga "  No seu sistema (dnf):"
        diga "      ${L}sudo dnf install -y python3${X}"
      elif command -v pacman >/dev/null 2>&1; then
        diga "  No seu sistema (pacman):"
        diga "      ${L}sudo pacman -S python${X}"
      else
        diga "  Instale o pacote python3 pelo gerenciador da sua distribuicao."
      fi ;;
    *)
      diga "  Baixe em https://www.python.org/downloads/" ;;
  esac
  echo ""
  nota "Depois de instalar, rode este instalador de novo."
  exit 1
fi

passo "Python: $($PY -c 'import sys; print(sys.version.split()[0])') ($PY)"

# ---------------------------------------------------------------- fonte
# Dois caminhos: rodando de dentro de um clone, ou baixado solto via curl.
AQUI=$(CDPATH= cd -- "$(dirname -- "$0")" 2>/dev/null && pwd || echo "")
TEMP=""

if [ -n "$AQUI" ] && [ -d "$AQUI/src/maestro_open" ]; then
  FONTE="$AQUI/src/maestro_open"
  passo "Instalando deste clone"
else
  passo "Baixando o Maestro Open"
  TEMP=$(mktemp -d 2>/dev/null || mktemp -d -t maestro)
  trap 'rm -rf "$TEMP"' EXIT INT TERM
  URL="https://codeload.github.com/$REPO/tar.gz/refs/heads/main"
  if command -v curl >/dev/null 2>&1; then
    curl -fsSL "$URL" -o "$TEMP/m.tar.gz"
  elif command -v wget >/dev/null 2>&1; then
    wget -qO "$TEMP/m.tar.gz" "$URL"
  else
    erro "Preciso de curl ou wget para baixar, e nao achei nenhum dos dois."
    nota "Alternativa: git clone https://github.com/$REPO && cd maestro-open && ./instalar.sh"
    exit 1
  fi
  tar -xzf "$TEMP/m.tar.gz" -C "$TEMP"
  FONTE="$TEMP/maestro-open-main/src/maestro_open"
  [ -d "$FONTE" ] || { erro "O pacote baixado veio sem src/maestro_open."; exit 1; }
fi

# ---------------------------------------------------------------- instalar
passo "Copiando para $LIB"
mkdir -p "$LIB" "$BIN"
rm -rf "$LIB/maestro_open"
cp -R "$FONTE" "$LIB/maestro_open"
find "$LIB/maestro_open" -name '__pycache__' -type d -exec rm -rf {} + 2>/dev/null || true

passo "Criando o comando em $BIN/maestro"
cat > "$BIN/maestro" <<ATALHO
#!/bin/sh
# Gerado pelo instalador do Maestro Open. Pode apagar para desinstalar.
PYTHONPATH="$LIB\${PYTHONPATH:+:\$PYTHONPATH}" exec "$PY" -m maestro_open.cli "\$@"
ATALHO
chmod 755 "$BIN/maestro"

# ---------------------------------------------------------------- conferir
if ! "$BIN/maestro" --versao >/dev/null 2>&1; then
  erro "Instalei, mas o comando nao rodou. Isso nao deveria acontecer."
  nota "Conte o que aconteceu em https://github.com/$REPO/issues"
  exit 1
fi

echo ""
diga "${V}Pronto.${X} $("$BIN/maestro" --versao)"
echo ""

case ":$PATH:" in
  *":$BIN:"*) ;;
  *)
    diga "  ${L}Falta um passo:${X} $BIN nao esta no seu PATH."
    echo ""
    PERFIL="$HOME/.profile"
    case "${SHELL:-}" in
      *zsh)  PERFIL="$HOME/.zshrc"  ;;
      *bash) PERFIL="$HOME/.bashrc" ;;
    esac
    diga "      echo 'export PATH=\"\$PATH:$BIN\"' >> $PERFIL"
    diga "      source $PERFIL"
    echo "" ;;
esac

diga "  Comece por:"
diga "      ${L}maestro censo${X}    ve o que voce ja tem"
diga "      ${L}maestro rotas${X}    monta o mapa pedido -> skill"
echo ""
nota "Nada disso manda dado pela rede. O registro fica em $DESTINO"
