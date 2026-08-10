<div align="center">

<img src="assets/banner.webp" alt="Maestro Open — lee lo que ya tienes y se adapta a ello" width="820">

# Maestro Open

**Lee la configuración de IA que ya tienes, y se adapta a ella.**

[![Licencia: MIT](https://img.shields.io/badge/Licencia-MIT-0E8A16.svg)](LICENSE)
[![Python 3.9+](https://img.shields.io/badge/Python-3.9%2B-1D76DB.svg)](https://www.python.org/)
[![Dependencias: cero](https://img.shields.io/badge/Dependencias-cero-5319E7.svg)](#por-qué-cero-dependencias)
[![Estado: en construcción](https://img.shields.io/badge/Estado-en%20construcci%C3%B3n-FBCA04.svg)](#estado-del-proyecto)

[Português](README.md) · [English](README.en.md) · **Español**

[Qué es](#qué-es) · [Cómo funciona](#cómo-funciona) · [Instalar](#instalar) · [Lo que no hace](#lo-que-no-hace) · [Contribuir](CONTRIBUTING.md)

</div>

---

## Qué es

Todo repositorio de "prompts increíbles" te dice **qué instalar**.

Maestro Open hace lo contrario: **lee lo que ya tienes** — tus skills, tus comandos, tus
agentes, tus servidores MCP, tus archivos de reglas — y moldea su propio comportamiento
según tu entorno.

No adaptas tu forma de trabajar a la herramienta. La herramienta descubre la tuya.

## Cómo funciona

Son tres piezas, y nada más:

```
   censo  ──────────►  registro  ─────────►  adaptadores
   lee lo que hay      el retrato de         escriben el formato
   en tu máquina       tu entorno            que entiende cada IA
                            │
                            ▼
                          rutas
                     mapa editable:
                   petición → la skill
```

| Pieza | Qué hace |
|---|---|
| **Censo** | recorre la máquina y arma el retrato: skills, comandos, agentes, MCPs, archivos de reglas |
| **Registro** | ese retrato, guardado **solo en tu máquina** |
| **Adaptadores** | toman el registro y escriben el formato que entiende cada IA |
| **Rutas** | un mapa `petición → skill`, sembrado por el censo y tuyo para editar |

### Sobre funcionar en varias IAs

Cada IA lee un lugar distinto:

| IA | Dónde lee |
|---|---|
| Claude Code | `~/.claude/skills/`, `CLAUDE.md` |
| Codex | `AGENTS.md` |
| Cursor | `.cursor/rules/` |
| Gemini CLI / Antigravity | `GEMINI.md` |

No existe un único archivo que las cuatro lean. Maestro Open lo resuelve con **un contenido
canónico y adaptadores que traducen** — escribes una vez y un comando genera el formato de
cada una. Funciona en todas por traducción, no por magia. Preferimos decírtelo en la
primera pantalla a que lo descubras en tu primera instalación.

## Instalar

> Todavía no. Mira [Estado del proyecto](#estado-del-proyecto) — la instalación llega en el
> hito M2.

Cuando esté listo, se verá así:

**Linux y macOS**
```bash
curl -fsSL https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.sh | sh
```

**Windows (PowerShell)**
```powershell
irm https://raw.githubusercontent.com/EzLeone-py/maestro-open/main/instalar.ps1 | iex
```

Después:
```bash
maestro censo     # descubre lo que tienes
maestro adapt     # se lo enseña a tu IA
maestro rotas     # abre el mapa para que lo ajustes
maestro doutor    # diagnóstico del entorno, listo para pegar en una issue
```

> Los comandos están en portugués porque es el primer idioma del proyecto. Hay alias en
> inglés planeados — ver la [issue #33](https://github.com/EzLeone-py/maestro-open/issues/33).

## Lo que no hace

Esta sección existe porque la promesa vaga es lo que más decepciona en un proyecto gratuito.

- **No envía nada por la red.** El censo no hace ninguna petición. Sin telemetría, sin
  "ping de instalación", sin contador de usuarios. Si algún día cambia, será opcional y
  tendrás que activarlo tú.
- **Nunca sube tu registro.** Vive en `~/.maestro-open/` y ahí se queda.
- **No reemplaza a tu IA.** Prepara el terreno; el trabajo lo sigue haciendo ella.
- **No instala skills por ti.** Descubre las que ya tienes. Instalar sigue siendo decisión
  tuya.
- **No adivina.** Las rutas son un archivo que lees y editas. Si se equivoca, lo corriges y
  a partir de ahí acierta.

## Por qué cero dependencias

Maestro Open usa **solo la biblioteca estándar de Python**.

Cada `pip install` de terceros es un motivo más para que la instalación falle en la máquina
de alguien — versión incompatible, red bloqueada, entorno virtual olvidado. Una instalación
que falla en silencio mata un proyecto gratuito antes de que tenga oportunidad. Nos cuesta
más código, y es el lado correcto por el que pagar.

## Estado del proyecto

Este repositorio es **público desde el primer commit**, así que lo que ves es un comienzo de
verdad, no un lanzamiento.

| Hito | Qué es | Estado |
|---|---|---|
| **M1** | fundación: licencia, documentación, estándares | hecho |
| **M2** | el cerebro: censo, registro, rutas, instaladores | en curso |
| **M3** | los adaptadores de las 4 IAs | pendiente |
| **M4** | controles: CI en 3 sistemas, pruebas, seguridad | pendiente |
| **M5** | curso gratuito y página | pendiente |

Todo el trabajo está abierto en
[issues](https://github.com/EzLeone-py/maestro-open/issues). Cada tarea lleva escrito su
criterio de "listo cuando".

## Privacidad

El censo lee configuración local — y la configuración local trae rutas con tu nombre de
usuario, nombres de proyecto y a veces nombres de cliente. Nos lo tomamos en serio:

- El registro **nunca sale de tu máquina**.
- El `.gitignore` bloquea el registro **antes de que exista**, para que no lo subas por
  accidente a un repositorio tuyo.
- `maestro redigir` reemplaza rutas, usuario, correo y nombres por `<redigido>` — úsalo
  antes de pegar un registro en una issue.
- Ningún ejemplo de este repositorio usa datos reales de nadie.

Detalles en [SECURITY.md](SECURITY.md).

## Contribuir

Lee [CONTRIBUTING.md](CONTRIBUTING.md). El resumen:

1. Toda tarea empieza por una **issue**.
2. El PR **cita la issue** (`Closes #12`).
3. Los controles tienen que estar en verde.

Si contribuyes con un agente de IA, encontrará las mismas reglas en
[`AGENTS.md`](AGENTS.md) y [`CLAUDE.md`](CLAUDE.md) — fueron escritos para eso.

¿Buscas por dónde empezar? Las issues con la etiqueta
[`boa-primeira-issue`](https://github.com/EzLeone-py/maestro-open/labels/boa-primeira-issue)
(buena primera issue).

> La documentación de contribución está en portugués por ahora. Las issues y pull requests
> en español son bienvenidas.

## Licencia y créditos

[MIT](LICENSE). Créditos y material de terceros en [NOTICE](NOTICE).
