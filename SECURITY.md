# Segurança

**Português** · [English](SECURITY.en.md) · [Español](SECURITY.es.md)

## Como reportar uma falha

**Não abra issue pública.**

Use a [aba Security do repositório](https://github.com/EzLeone-py/maestro-open/security/advisories/new)
para abrir um aviso privado.

Você recebe resposta em **até 5 dias**. Se a falha for confirmada, combinamos a data de
divulgação junto com você e o crédito fica no `NOTICE`, a menos que prefira anonimato.

## O que este projeto lê da sua máquina

O censo precisa ler configuração local para funcionar. Concretamente:

| Onde | O que |
|---|---|
| `~/.claude/skills/`, `agents/`, `commands/` | nomes e descrições das suas skills |
| configuração de MCP | nomes dos servidores |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/` | as regras que você já escreveu |

Isso costuma conter **caminho com o seu nome de usuário, nome de projeto e às vezes nome de
cliente**. É dado sensível, e tratamos como tal.

## O que ele não faz

- **Não faz requisição de rede.** Nenhuma. Sem telemetria, sem verificação de versão, sem
  contador de instalação.
- **Não lê o conteúdo dos seus arquivos de projeto.** Só a configuração das ferramentas.
- **Não lê `.env` nem arquivo de credencial.** Se encontrar um no caminho, ignora e não
  registra sequer o nome.
- **Não envia o registro para lugar nenhum.** Ele fica em `~/.maestro-open/`.

## As barreiras

1. O `.gitignore` bloqueia o registro **antes de o arquivo existir** — para você não
   commitá-lo por acidente em nenhum repositório seu.
2. `maestro redigir` troca caminho, usuário, e-mail e nomes próprios por `<redigido>`. Use
   antes de colar um registro numa issue ou num fórum.
3. O CI roda um varredor de segredo em **todo PR**. Chave, token ou caminho pessoal no diff
   reprova o merge automaticamente.
4. Nenhum exemplo deste repositório usa dado real de ninguém.

## Se você já commitou um registro por acidente

Acontece. Faça nesta ordem:

1. **Considere vazado** tudo o que estava lá. Se havia chave, revogue agora — antes de
   qualquer outra coisa.
2. Remova o arquivo do histórico (`git filter-repo` ou o BFG). Apagar num commit novo não
   basta: o conteúdo continua no histórico.
3. Force o push e avise quem tiver clonado.

## Versões suportadas

Enquanto o projeto estiver antes da v1.0, só a `main` recebe correção de segurança.
