<!-- Este arquivo e' copia de AGENTS.md. Editou um, edite o outro.
     Os dois existem porque agentes diferentes leem nomes diferentes. -->

# Instruções para agentes de IA

Este arquivo vale para **qualquer agente, de qualquer modelo**, trabalhando neste
repositório: Codex, Claude Code, Cursor, Gemini, Antigravity, Windsurf, Cline, o que for.

`CLAUDE.md` contém o mesmo conteúdo, para agentes que leem aquele nome.

---

## Antes de escrever qualquer linha

**Existe uma issue para o que você vai fazer?**

- Não → crie a issue primeiro, com o critério de "pronto quando".
- Sim → comente nela que você começou.

Este projeto segue a ordem `backlog → coordenadas → organização → issue → código`. Um PR
que chega sem issue é recusado, por melhor que seja o código.

## O que este projeto é

O Maestro Open lê o ambiente de IA que a pessoa já tem — skills, comandos, agentes,
servidores MCP, arquivos de regra — e gera, para cada IA, o arquivo que aquela IA entende.

Três peças: **censo** (descobre) → **registro** (guarda, só local) → **adaptadores**
(traduzem). Mais **rotas**, o mapa editável `pedido → skill`.

## As cinco regras que reprovam um PR

**1. Dependência zero em runtime.** Só biblioteca padrão do Python. Se a sua solução começa
com "instala o pacote X", ela está errada aqui. Escreva o código. Se acha que há exceção,
abra issue antes — não venha com o `requirements.txt` no diff.

**2. Nenhum dado real.** Nada de caminho com nome de usuário, nome de cliente, e-mail,
telefone, chave ou token. Nem em código, nem em teste, nem em exemplo, nem em comentário.
Os dados de teste são fictícios. O repositório é público.

**3. As fronteiras são contrato.**

| Módulo | Pode | Não pode |
|---|---|---|
| `censo.py` | ler o ambiente e devolver dado | conhecer adaptador, escrever arquivo |
| `adaptadores/*` | receber o registro e escrever o formato | ler disco direto, chamar o censo |
| `registro.py` | ler e gravar o arquivo do registro | qualquer outra coisa |
| `redigir.py` | redigir texto | importar qualquer coisa do projeto |

Precisou furar? O desenho está errado. Abra issue sobre o desenho.

**4. Quebra de linha.** `.sh` e `.command` em LF, sempre. CRLF neles dá erro de
interpretador no Mac e no Linux. O `.gitattributes` já força — não o contrarie.

**5. O PR cita a issue.** `Closes #12` no corpo. Sem isso o quadro não fecha sozinho.

## Como fazer um PR aqui

```bash
git switch -c feat/12-nome-curto      # o número é o da issue
# ... trabalho ...
python -m pytest && python -m ruff check .
git commit -m "feat(censo): detectar servidores MCP"
```

Corpo do PR:
```
O que mudou e por quê, em 2 ou 3 linhas.

Closes #12
```

## O que NÃO fazer sem perguntar

- Adicionar dependência
- Mudar a estrutura de pastas
- Mudar o formato do registro (quebra a instalação de quem já usa)
- Renomear comando público
- Trocar a licença ou mexer no `NOTICE`
- Commitar direto na `main`

## Quando terminar

Antes de dizer que está pronto, rode e **olhe a saída**:

```bash
python -m pytest
python -m ruff check .
```

Não diga "deve funcionar". Rode. Se não deu para rodar, diga que não deu e por quê — um
"não consegui testar" honesto vale mais do que um "pronto" que quebra na mão de quem
instalar.
