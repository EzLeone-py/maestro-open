# How to contribute

[Português](CONTRIBUTING.md) · **English** · [Español](CONTRIBUTING.es.md)

Thanks for getting this far. This guide is deliberately short.

## The order, and why it exists

```
backlog  →  direction  →  structure  →  issue  →  code  →  PR
```

Code before issue is the most expensive mistake: work nobody asked for, two people in the
same file, an architecture decision taken in the middle of a diff. The order above isn't
bureaucracy — it's what stops you from redoing things.

## The flow

**1. Every task starts as an issue.** Fix, improvement, new feature, docs, deploy. If
there's no issue, open one. If there is, comment that you're taking it.

**2. One branch per issue.**

```bash
git switch -c feat/12-windows-installer
```

The number is the issue number. Prefixes: `feat/`, `fix/`, `docs/`, `chore/`, `test/`.

**3. Conventional Commits.**

```
feat(censo): detect MCP servers in the config file
fix(instalar): correct the executable bit on macOS
```

**4. The PR references the issue.**

```
Closes #12
```

Without it the board doesn't close by itself and someone has to do it by hand. The PR
template already has the field — don't delete it.

**5. The gates must be green.** CI runs on Windows, macOS and Linux. One red system fails
the PR even if the other two pass: an installer tested on a single system isn't an
installer.

## The rules that aren't negotiable

**Zero runtime dependencies.** Python standard library only. If you think you need a
package, open an issue explaining why *before* writing the code — the answer will probably
be no, and it's better to find that out first.

**No real data.** No path with a username, no client name, e-mail, key or token enters this
repository. Test fixtures are fictional. CI has a scanner that fails the PR if something
slips, but you are the first barrier.

**Module boundaries are a contract, not a suggestion:**

- `censo.py` **does not know about adapters**. It discovers and returns data.
- An adapter **does not read the disk**. It receives the registry and writes its format.
- Only `registro.py` touches the registry file. One owner per file.
- `redigir.py` **imports nothing** from the project — it's the security piece and has to be
  testable on its own.

These are enforced by `tests/unit/test_arquitetura.py`. If your code needs to break one,
the design is wrong: open an issue about the design, not about the import.

## Running locally

```bash
git clone https://github.com/EzLeone-py/maestro-open.git
cd maestro-open

python -m pytest              # tests
python -m ruff check .        # lint
```

None of that is a dependency of the product — only of development.

## If you contribute using an AI agent

Good, the project was built for that. The same rules live in [`AGENTS.md`](AGENTS.md) and
[`CLAUDE.md`](CLAUDE.md), in the format each agent family reads. Point your agent there
before starting.

Two things agents get wrong here, and both fail the PR:

1. **Opening a PR with no issue.** Ask it to create the issue first.
2. **Installing a package to solve the problem.** Here, the answer is to write the code.

## Reporting a security issue

Don't open a public issue. See [SECURITY.md](SECURITY.md).

## Language

The canonical version of this guide is [the Portuguese one](CONTRIBUTING.md) — if the two
ever disagree, that one wins. **Issues and pull requests in English are very welcome.**

## License

By contributing, you agree your contribution is licensed under the [MIT license](LICENSE).
