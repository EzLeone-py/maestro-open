# Seguridad

[Português](SECURITY.md) · [English](SECURITY.en.md) · **Español**

## Reportar una vulnerabilidad

**No abras una issue pública.**

Usa la [pestaña Security](https://github.com/EzLeone-py/maestro-open/security/advisories/new)
para abrir un aviso privado.

Recibes respuesta en **hasta 5 días**. Si se confirma, acordamos contigo la fecha de
divulgación, y el crédito queda en `NOTICE` salvo que prefieras el anonimato.

## Qué lee este proyecto de tu máquina

El censo necesita leer configuración local para funcionar. En concreto:

| Dónde | Qué |
|---|---|
| `~/.claude/skills/`, `agents/`, `commands/` | nombres y descripciones de tus skills |
| configuración de MCP | **solo los nombres** de los servidores |
| `AGENTS.md`, `CLAUDE.md`, `GEMINI.md`, `.cursor/rules/` | las reglas que ya escribiste |

Eso suele contener **rutas con tu nombre de usuario, nombres de proyecto y a veces nombres
de cliente**. Son datos sensibles y los tratamos como tales.

## Lo que no hace

- **Ninguna petición de red.** Ninguna. Sin telemetría, sin comprobación de versión, sin
  contador de instalaciones.
- **No lee el contenido de los archivos de tus proyectos.** Solo la configuración de las
  herramientas.
- **No lee `.env` ni archivos de credenciales.** Si encuentra uno, lo ignora y ni siquiera
  registra el nombre.
- **Nunca envía tu registro a ningún sitio.** Vive en `~/.maestro-open/`.

## Las barreras

1. El `.gitignore` bloquea el registro **antes de que el archivo exista**, para que no lo
   subas por accidente a un repositorio tuyo.
2. `maestro redigir` reemplaza rutas, usuario, correo y nombres por `<redigido>`. Úsalo
   antes de pegar un registro en una issue o un foro.
3. El CI ejecuta un escáner de secretos en **cada PR**. Una clave, un token o una ruta
   personal en el diff reprueba el merge automáticamente.
4. Ningún ejemplo de este repositorio usa datos reales de nadie.

## Lo que la redacción no promete

Quita lo que aparece en **rutas, configuración y salida de error** — que es de donde
vienen las fugas de verdad. **No** adivina nombres propios en medio de un texto libre.
Redactar texto libre con seguridad es un problema abierto, y prometerlo sería mentira.
Lee antes de pegar.

## Si ya subiste un registro por accidente

Pasa. En este orden:

1. **Considera filtrado todo lo que estaba ahí.** Si había una clave, revócala ya — antes
   que cualquier otra cosa.
2. Elimina el archivo del historial (`git filter-repo` o BFG). Borrarlo en un commit nuevo
   no basta: el contenido sigue en el historial.
3. Haz force push y avisa a quien haya clonado.

## Versiones soportadas

Antes de la v1.0, solo `main` recibe correcciones de seguridad.
