<div align="center">

<img src="assets/banner.webp" alt="Maestro Open — lê o que você já tem e se molda a isso" width="820">

# Maestro Open

**Lê o que você já tem de IA e se molda a isso.**

[![Licença: MIT](https://img.shields.io/badge/Licen%C3%A7a-MIT-0E8A16.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-1D76DB.svg)](https://www.python.org/)
[![Dependências: zero](https://img.shields.io/badge/Depend%C3%AAncias-zero-5319E7.svg)](#por-que-dependência-zero)
[![Status: em construção](https://img.shields.io/badge/Status-em%20constru%C3%A7%C3%A3o-FBCA04.svg)](#estado-do-projeto)

**Português** · [English](README.en.md) · [Español](README.es.md)

[O que é](#o-que-é) · [Como funciona](#como-funciona) · [Instalar](#instalar) · [O que ele não faz](#o-que-ele-não-faz) · [Contribuir](CONTRIBUTING.md)

</div>

---

## O que é

Todo repositório de "prompts incríveis" te diz **o que instalar**.

O Maestro Open faz o contrário: **ele lê o que você já tem** — suas skills, seus comandos,
seus agentes, seus servidores MCP, seus arquivos de regra — e molda o próprio comportamento
ao seu ambiente.

Você não adapta seu jeito de trabalhar à ferramenta. A ferramenta descobre o seu.

## Como funciona

São três peças, e só isso:

```
   censo  ──────────►  registro  ──────────►  adaptadores
   lê o que existe     o retrato do          escrevem o formato
   na sua máquina      seu ambiente          de cada IA
                            │
                            ▼
                          rotas
                     mapa editável:
                   pedido → a skill certa
```

| Peça | O que faz |
|---|---|
| **Censo** | varre a máquina e monta o retrato: skills, comandos, agentes, MCPs, arquivos de regra |
| **Registro** | esse retrato, guardado **só na sua máquina** |
| **Adaptadores** | pegam o registro e escrevem o formato que cada IA entende |
| **Rotas** | um mapa `pedido → skill` que nasce do censo e você edita como quiser |

### Sobre rodar em várias IAs

Cada IA lê um lugar diferente:

| IA | Onde ela lê |
|---|---|
| Claude Code | `~/.claude/skills/`, `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Cursor | `.cursor/rules/` |
| Gemini CLI / Antigravity | `GEMINI.md` |

Não existe um arquivo único que as quatro leiam. O Maestro Open resolve isso com **um
conteúdo canônico e adaptadores que traduzem** — você escreve uma vez, um comando gera o
formato de cada uma. Funciona em todas por tradução, não por mágica. Preferimos dizer isso
na primeira tela a você descobrir na primeira instalação.

## Instalar

> Ainda não. Veja [Estado do projeto](#estado-do-projeto) — a instalação entra no marco M2.

Quando estiver pronto, será assim:

**Linux e macOS**
```bash
curl -fsSL https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.sh | sh
```

**Windows (PowerShell)**
```powershell
irm https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.ps1 | iex
```

Depois:
```bash
maestro censo     # descobre o que você tem
maestro adapt     # ensina isso à sua IA
maestro rotas     # abre o mapa para você ajustar
maestro doutor    # diagnóstico do ambiente, pronto para colar numa issue
```

## O que ele não faz

Esta seção existe porque promessa vaga é o que mais decepciona em projeto gratuito.

- **Não manda nada pela rede.** O censo não faz requisição. Sem telemetria, sem "ping de
  instalação", sem contador de usuários. Se um dia isso mudar, será opcional e você
  precisará ligar.
- **Não sobe o seu registro para lugar nenhum.** Ele nasce em `~/.maestro-open/` e fica lá.
- **Não substitui a sua IA.** Ele prepara o terreno; quem trabalha continua sendo ela.
- **Não instala skills para você.** Ele descobre as que você já tem. Instalar continua
  sendo escolha sua.
- **Não adivinha.** As rotas são um arquivo que você lê e edita. Se ele errar, você corrige
  e ele passa a acertar.

## Por que dependência zero

O Maestro Open usa **apenas a biblioteca padrão do Python**.

Todo `pip install` de terceiro é mais um motivo para a instalação falhar na máquina de
alguém — versão incompatível, rede bloqueada, ambiente virtual esquecido. Instalação que
falha calada mata projeto gratuito antes de ele ter chance. Custa mais código do nosso
lado, e é o lado certo de pagar.

## Estado do projeto

Este repositório é **público desde o primeiro commit**, então o que você está vendo é o
começo de verdade, não um lançamento.

| Marco | O que é | Estado |
|---|---|---|
| **M1** | fundação: licença, documentação, padrões | em andamento |
| **M2** | o cérebro: censo, registro, rotas, instaladores | a fazer |
| **M3** | os adaptadores das 4 IAs | a fazer |
| **M4** | portões: CI nos 3 sistemas, testes, segurança | a fazer |
| **M5** | curso gratuito e página | a fazer |

O trabalho todo está aberto em [issues](https://github.com/EzLeone-py/maestro-open/issues).
Cada tarefa tem um critério de "pronto quando" escrito.

## Privacidade

O censo lê configuração local — e configuração local tem caminho com o seu nome de usuário,
nome de projeto e, às vezes, nome de cliente. Levamos isso a sério:

- O registro **nunca sai da sua máquina**.
- O `.gitignore` bloqueia o registro **antes de ele existir**, para você não commitá-lo por
  acidente num repositório seu.
- `maestro redigir` troca caminho, usuário, e-mail e nomes por `<redigido>` — use isso antes
  de colar um registro numa issue.
- Nenhum exemplo neste repositório usa dado real de ninguém.

Detalhes em [SECURITY.md](SECURITY.md).

## Contribuir

Leia o [CONTRIBUTING.md](CONTRIBUTING.md). O resumo:

1. Toda tarefa começa por uma **issue**.
2. O PR **cita a issue** (`Closes #12`).
3. Os portões precisam estar verdes.

Se você usa um agente de IA para contribuir, ele encontra as mesmas regras em
[`AGENTS.md`](AGENTS.md) e [`CLAUDE.md`](CLAUDE.md) — foram escritos para isso.

Procurando por onde começar? As issues marcadas
[`boa-primeira-issue`](https://github.com/EzLeone-py/maestro-open/labels/boa-primeira-issue).

## Licença e créditos

[MIT](LICENSE). Créditos e material de terceiros em [NOTICE](NOTICE).
