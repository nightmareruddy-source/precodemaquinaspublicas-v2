# Preço de Máquinas Públicas V2

Sistema FastAPI + sqlite3 puro para consulta de preços públicos de máquinas, caminhões e equipamentos.

## Render

Start Command:

```bash
uvicorn main:app --host 0.0.0.0 --port $PORT
```

## Rotas

- `/health`: status da aplicação.
- `/rodar-fetcher`: executa coletor modular.
- `/maquinas`: lista registros do SQLite.
- `/tabela`: interface HTML simples.

## Fontes

- `fonte_manual_seed`: sempre funciona e garante registros demonstrativos.
- `fonte_pncp_web`: tenta coletar páginas públicas do PNCP; se falhar, registra erro e não quebra o sistema.
- `fonte_compras_gov`: preparada para ativação futura após validação de endpoint.

## Banco

O SQLite é criado automaticamente em `data/pm_publicas.db`.
