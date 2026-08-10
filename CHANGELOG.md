# Changelog

Tudo que mudou no Maestro Open, do mais novo para o mais antigo.

O formato segue [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/) e as versões
seguem [SemVer](https://semver.org/lang/pt-BR/).

> Este arquivo fica só em português, e é o único do repositório assim. README,
> CONTRIBUTING e SECURITY têm versão em inglês e espanhol porque são a porta de entrada;
> o changelog é histórico de manutenção, e manter três cópias dele em dia é a receita
> para as três divergirem.

---

## [Não lançado]

O que já está no `main` e ainda não entrou numa versão publicada.

### Adicionado

- **Censo do ambiente** (`censo.py`) — varre skills, comandos, agentes, servidores MCP e
  arquivos de regra que já existem na máquina. Só lê: nunca abre arquivo para escrita.
- **Registro** (`registro.py`) — dono único de `~/.maestro-open/registro.json`, com
  escrita atômica. Fica fora de qualquer pasta versionada, de propósito.
- **Redação de dados** (`redigir.py`) — troca caminho, usuário, e-mail e nome de cliente
  por `<redigido>` antes de qualquer coisa sair na tela ou em arquivo. Não importa nada do
  resto do projeto, para não haver caminho pelo qual um dado escape sem passar por aqui.
- **Mapa de rotas** (`rotas.py`) — pedido em linguagem normal → skill que atende, semeado
  pelo censo e editável à mão. A escolha do termo é por peso tipo TF-IDF, escrita sem
  nenhuma dependência.
- **Quatro adaptadores** — Claude Code (`CLAUDE.md` + `~/.claude/skills`), Codex
  (`AGENTS.md`), Cursor (`.cursor/rules/`) e Gemini/Antigravity (`GEMINI.md`). Escrevem
  entre marcadores e sempre no fim do arquivo, para nunca destruir o que você já tinha.
- **`maestro adapt --all`** — detecta quais IAs existem na máquina e configura só essas.
- **Instaladores** `instalar.sh` e `instalar.ps1` — sem `pip`, sem ambiente virtual:
  copiam para `~/.maestro-open/lib` e põem um atalho no PATH.
- **`maestro doutor`** — diagnóstico de ambiente que imprime versão de Python, sistema,
  onde procurou, o que achou e o que falta. A saída já sai redigida, e sempre termina
  dizendo qual é o próximo passo.
- **CLI** com `censo · adapt · rotas · rotar · redigir · doutor`.
- **Documentação em três idiomas** — README, CONTRIBUTING e SECURITY em português, inglês
  e espanhol, com seletor no topo.
- **`AGENTS.md` e `CLAUDE.md`** com o padrão da casa, para que um agente de qualquer
  modelo abra o repositório e trabalhe do mesmo jeito.

### Qualidade

- **64 testes** em `tests/unit/`, incluindo um **contrato de arquitetura executável**: as
  fronteiras entre módulos são verificadas por AST, não por combinado verbal.
- **CI em 11 jobs** — Linux, macOS e Windows × duas versões de Python, mais instalação
  limpa de verdade nos três sistemas.
- **Varredura de segredo em todo PR**, reprovando o merge (`.github/varrer_segredo.py`).
- **Teste de mutação** (mutmut) agendado nos dois módulos que mais importam, censo e
  redação. Roda só no Ubuntu — o mutmut não funciona nativamente no Windows
  (boxed/mutmut#397).
- **ruff** limpo, incluindo os scripts dentro de `.github/` — que por padrão ficam de fora
  porque a pasta é oculta, e por isso passaram despercebidos até a CI reprovar.

### Segurança

- O `.gitignore` bloqueia o registro local **desde o primeiro commit**, antes de existir
  código que o gerasse.
- O `.gitattributes` fixa quebra de linha LF **antes de entrar o primeiro script**, para
  não haver um único commit com CRLF no histórico.
- Nenhuma telemetria. O Maestro Open não manda nada para lugar nenhum.

---

## Como este arquivo é mantido

Cada entrada aqui corresponde a um PR mesclado, e todo PR nasce de uma issue — o padrão
está no `CONTRIBUTING.md`. Se você mudou algo que o usuário percebe, acrescente a linha
aqui no mesmo PR: changelog escrito depois é changelog inventado.
