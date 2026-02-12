[![CI](https://github.com/SEU_USUARIO/SEU_REPOSITORIO/actions/workflows/ci.yml/badge.svg)](https://github.com/SEU_USUARIO/SEU_REPOSITORIO/actions/workflows/ci.yml)

# CRUD FastAPI

API com autenticação JWT e tarefas vinculadas ao usuário autenticado.

## Testes

Executar via Docker Compose (recomendado para portfólio/vaga):

```bash
docker compose run --rm test
```

Atalho com Makefile:

```bash
make test
```

Atalho no Windows (PowerShell):

```powershell
.\scripts\test.ps1
```

Opcionalmente, executar localmente:

```bash
pytest -q
```

Os testes usam banco isolado por execução (SQLite temporário), sem depender do banco local.

## CI

O workflow `CI` em `.github/workflows/ci.yml` executa os testes em `push` e `pull_request`.

> Atualize `SEU_USUARIO/SEU_REPOSITORIO` no badge para o caminho real do seu repositório no GitHub.
