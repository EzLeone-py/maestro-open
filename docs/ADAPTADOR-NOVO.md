# Escrever um adaptador novo

Um adaptador ensina o Maestro Open a falar com mais uma IA. É a contribuição mais
útil que alguém pode fazer aqui, e a mais curta: **os quatro que já existem têm
menos de 30 linhas cada.**

## O que um adaptador faz, e o que ele não faz

| Faz | Não faz |
|---|---|
| recebe o registro e o mapa de rotas prontos | ler o disco atrás de skill |
| escreve o formato da IA dele | chamar o censo |
| diz se aquela IA existe na máquina | decidir o que entra no registro |

Se o seu adaptador precisa de um dado que o registro não tem, **quem muda é o censo**,
não o adaptador. Abra uma issue explicando o dado que falta.

## O mínimo

Crie `src/maestro_open/adaptadores/suaia.py`:

```python
# -*- coding: utf-8 -*-
"""Sua IA — le `SUAIA.md` na raiz do projeto."""

import os

from .base import Adaptador


class SuaIA(Adaptador):
    nome = "suaia"              # o que a pessoa digita em --ia
    arquivo = "SUAIA.md"        # relativo ao projeto (ou à casa)
    no_projeto = True           # False = escreve na pasta do usuário
    comentario = "html"         # "html" = <!-- --> · "hash" = #

    def instalada(self, casa, projeto):
        """Esta IA dá sinal de existir nesta máquina?"""
        return (os.path.isfile(self.destino(casa, projeto))
                or os.path.isdir(os.path.join(casa, ".suaia")))
```

E registre em `adaptadores/__init__.py`, na lista `TODOS`.

Pronto. Você herdou a escrita entre marcadores, a preservação do arquivo da pessoa, a
escrita atômica e o conteúdo do bloco.

## Quando o formato foge do padrão

Sobrescreva só o que muda. O `cursor.py` é o exemplo: ele precisa de frontmatter, então
sobrescreve `bloco()` e chama o `super()`:

```python
def bloco(self, registro, mapa):
    frontmatter = "---\ndescription: ...\nalwaysApply: false\n---\n"
    return frontmatter + "\n" + super().bloco(registro, mapa)
```

Se a IA não usa Markdown, sobrescreva `corpo()` inteiro. Se ela usa `#` para comentário
em vez de `<!-- -->`, basta `comentario = "hash"`.

## A regra que não se negocia

**O arquivo de destino é da pessoa.** `CLAUDE.md` e `AGENTS.md` costumam ter meses de
regra escrita à mão. O seu adaptador escreve **entre os marcadores** e preserva o resto
byte a byte — isso a base já faz, e o seu trabalho é não estragar.

Se você sobrescrever `escrever()`, você está assumindo essa responsabilidade. Pense duas
vezes: quase nunca é necessário.

## Testar

Copie `tests/unit/test_adaptadores.py` e garanta pelo menos estes quatro:

1. conteúdo anterior do arquivo sobrevive
2. rodar duas vezes não duplica o bloco
3. a segunda rodada troca o conteúdo do bloco
4. a quebra de linha é LF

```bash
python -m pytest tests/unit/test_adaptadores.py -q
python -m ruff check .
```

## Abrir o PR

1. Uma issue antes (`Adaptador para <IA>`), com o critério de "pronto quando".
2. Um ramo: `feat/<n>-adaptador-suaia`.
3. O PR cita a issue: `Closes #N`.
4. No corpo, conte **onde aquela IA lê a configuração** e como você confirmou. Um link
   para a documentação oficial dela vale mais que qualquer explicação.

## O que a gente vai perguntar na revisão

- Você testou com uma instalação real daquela IA, ou só supôs o caminho?
- O `instalada()` dá falso positivo em máquina que não tem a ferramenta?
- Se a pessoa já tinha esse arquivo, ele sobreviveu?
