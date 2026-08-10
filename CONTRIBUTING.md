# Como contribuir

**Português** · [English](CONTRIBUTING.en.md) · [Español](CONTRIBUTING.es.md)

Obrigado por chegar até aqui. Este guia é curto de propósito.

## A ordem, e por que ela existe

```
backlog  →  coordenadas  →  organização  →  issue  →  código  →  PR
```

Código antes de issue é o erro que mais custa caro: trabalho feito que ninguém pediu,
duas pessoas no mesmo arquivo, decisão de arquitetura tomada no meio de um diff. A ordem
acima não é burocracia — é o que evita refazer.

## O fluxo

**1. Toda tarefa começa por uma issue.** Correção, melhoria, função nova, ajuste de
documentação, deploy. Se não tem issue, abra uma. Se já existe, comente que você vai pegar.

**2. Um ramo por issue.**

```bash
git switch -c feat/12-instalador-windows
```

O número do ramo é o número da issue. Prefixos: `feat/`, `fix/`, `docs/`, `chore/`, `test/`.

**3. Commits no padrão Conventional Commits.**

```
feat(censo): detectar servidores MCP no arquivo de configuração
fix(instalar): corrigir bit de execução no macOS
docs(readme): explicar por que dependência zero
```

**4. O PR cita a issue no corpo.**

```
Closes #12
```

Sem isso o quadro não fecha sozinho e alguém precisa fechar na mão. O template de PR já
traz o campo — não apague.

**5. Os portões precisam estar verdes.** O CI roda em Windows, macOS e Linux. Um sistema
vermelho reprova o PR, mesmo que passe nos outros dois: instalador que só foi testado num
sistema não é instalador.

## As regras que não se negociam

**Dependência zero em runtime.** Só a biblioteca padrão do Python. Se você acha que precisa
de um pacote, abra uma issue explicando o porquê antes de escrever o código — a resposta
provavelmente será não, e é melhor descobrir isso antes.

**Nada de dado real.** Nenhum caminho com nome de usuário, nome de cliente, e-mail, chave
ou token entra neste repositório. Os exemplos são fictícios. O CI tem um varredor que
reprova o PR se algo escapar, mas a primeira barreira é você.

**As fronteiras entre módulos são contrato, não sugestão:**

- `censo.py` **não conhece adaptador**. Ele descobre e devolve dado.
- Adaptador **não lê disco direto**. Recebe o registro pronto e escreve o formato dele.
- Só `registro.py` toca no arquivo do registro. Um dono por arquivo.
- `redigir.py` **não depende de nada** do projeto — é a peça de segurança e precisa ser
  testável sozinha.

Se o seu código precisa furar uma dessas, o desenho está errado. Abra a issue e vamos
conversar sobre o desenho, não sobre o import.

## Rodando localmente

```bash
git clone https://github.com/EzLeone-py/maestro-open.git
cd maestro-open

python -m pytest              # testes
python -m ruff check .        # lint
python -m ruff format .       # formatação
```

Nada disso é dependência do produto — só do desenvolvimento.

## Se você usa um agente de IA para contribuir

Ótimo, o projeto foi feito para isso. As mesmas regras estão em [`AGENTS.md`](AGENTS.md) e
[`CLAUDE.md`](CLAUDE.md), no formato que cada família de agente lê. Aponte seu agente para
lá antes de começar.

Duas coisas que agentes costumam errar aqui, e que reprovam o PR:

1. **Abrir PR sem issue.** Peça para ele criar a issue primeiro.
2. **Instalar um pacote para resolver o problema.** Aqui a resposta é escrever o código.

## Reportando falha de segurança

Não abra issue pública. Veja [SECURITY.md](SECURITY.md).

## Licença

Ao contribuir, você concorda que sua contribuição é licenciada sob a [MIT](LICENSE).
