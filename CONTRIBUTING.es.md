# Cómo contribuir

[Português](CONTRIBUTING.md) · [English](CONTRIBUTING.en.md) · **Español**

Gracias por llegar hasta aquí. Esta guía es corta a propósito.

## El orden, y por qué existe

```
backlog  →  rumbo  →  organización  →  issue  →  código  →  PR
```

Código antes que issue es el error que sale más caro: trabajo que nadie pidió, dos
personas en el mismo archivo, una decisión de arquitectura tomada en medio de un diff.
El orden de arriba no es burocracia: es lo que evita rehacer.

## El flujo

**1. Toda tarea empieza por una issue.** Corrección, mejora, función nueva, documentación,
deploy. Si no hay issue, abre una. Si ya existe, comenta que la tomas.

**2. Una rama por issue.**

```bash
git switch -c feat/12-instalador-windows
```

El número es el de la issue. Prefijos: `feat/`, `fix/`, `docs/`, `chore/`, `test/`.

**3. Conventional Commits.**

```
feat(censo): detectar servidores MCP en el archivo de configuración
fix(instalar): corregir el bit de ejecución en macOS
```

**4. El PR cita la issue.**

```
Closes #12
```

Sin eso el tablero no se cierra solo y alguien tiene que hacerlo a mano. La plantilla de
PR ya trae el campo — no lo borres.

**5. Los controles tienen que estar en verde.** El CI corre en Windows, macOS y Linux. Un
sistema en rojo reprueba el PR aunque los otros dos pasen: un instalador probado en un
solo sistema no es un instalador.

## Las reglas que no se negocian

**Cero dependencias en runtime.** Solo la biblioteca estándar de Python. Si crees que
necesitas un paquete, abre una issue explicando por qué *antes* de escribir el código —
la respuesta probablemente sea no, y es mejor saberlo primero.

**Nada de datos reales.** Ninguna ruta con nombre de usuario, nombre de cliente, correo,
clave o token entra en este repositorio. Los datos de prueba son ficticios. El CI tiene un
escáner que reprueba el PR si algo se escapa, pero la primera barrera eres tú.

**Las fronteras entre módulos son contrato, no sugerencia:**

- `censo.py` **no conoce los adaptadores**. Descubre y devuelve datos.
- Un adaptador **no lee el disco**. Recibe el registro y escribe su formato.
- Solo `registro.py` toca el archivo del registro. Un dueño por archivo.
- `redigir.py` **no importa nada** del proyecto — es la pieza de seguridad y tiene que
  poder probarse sola.

Están garantizadas por `tests/unit/test_arquitetura.py`. Si tu código necesita romper una,
el diseño está mal: abre una issue sobre el diseño, no sobre el import.

## Correr localmente

```bash
git clone https://github.com/EzLeone-py/maestro-open.git
cd maestro-open

python -m pytest              # pruebas
python -m ruff check .        # lint
```

Nada de eso es dependencia del producto — solo del desarrollo.

## Si contribuyes con un agente de IA

Bien, el proyecto se hizo para eso. Las mismas reglas están en [`AGENTS.md`](AGENTS.md) y
[`CLAUDE.md`](CLAUDE.md), en el formato que lee cada familia de agente. Apunta tu agente
ahí antes de empezar.

Dos cosas que los agentes suelen equivocar aquí, y las dos reprueban el PR:

1. **Abrir un PR sin issue.** Pídele que cree la issue primero.
2. **Instalar un paquete para resolver el problema.** Aquí la respuesta es escribir el código.

## Reportar un fallo de seguridad

No abras una issue pública. Mira [SECURITY.md](SECURITY.md).

## Idioma

La versión canónica de esta guía es [la portuguesa](CONTRIBUTING.md) — si las dos llegan a
discrepar, gana esa. **Las issues y pull requests en español son bienvenidas.**

## Licencia

Al contribuir, aceptas que tu contribución se licencia bajo la [licencia MIT](LICENSE).
