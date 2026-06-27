from __future__ import annotations

from fastapi import FastAPI, Query
from fastapi.responses import HTMLResponse

from database import create_db, list_records, count_records

APP_VERSION = "2.0.0-sqlite"
app = FastAPI(title="Preço de Máquinas Públicas", version=APP_VERSION)
create_db()


@app.get("/")
def home():
    return {"ok": True, "projeto": "Preço de Máquinas Públicas", "version": APP_VERSION}


@app.get("/health")
def health():
    return {"status": "ok", "version": APP_VERSION, "database_records": count_records()}


@app.get("/maquinas")
def maquinas(q: str | None = Query(default=None), tipo: str | None = Query(default=None)):
    query = q or tipo
    return list_records(query=query)


@app.get("/rodar-fetcher")
def rodar_fetcher():
    try:
        from fetcher import main as run_fetcher
        return run_fetcher()
    except Exception as exc:
        return {"ok": False, "recebidos": 0, "categorizados": 0, "inseridos": 0, "erros": [str(exc)], "fontes": []}


@app.get("/tabela", response_class=HTMLResponse)
def tabela():
    return """
    <!doctype html>
    <html lang="pt-BR">
    <head>
      <meta charset="utf-8">
      <meta name="viewport" content="width=device-width, initial-scale=1">
      <title>Preço de Máquinas Públicas</title>
      <style>
        body { font-family: Arial, sans-serif; margin: 0; background: #f3f4f6; color: #111827; }
        .wrap { max-width: 1180px; margin: 24px auto; background: #fff; padding: 22px; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,.08); }
        h1 { margin: 0 0 8px; font-size: 24px; }
        .muted { color: #6b7280; margin-bottom: 18px; }
        .bar { display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
        input, button { padding: 10px; border: 1px solid #d1d5db; border-radius: 8px; }
        input { min-width: 280px; flex: 1; }
        button { cursor: pointer; background: #111827; color: #fff; }
        button.secondary { background: #374151; }
        #status { margin: 12px 0; font-weight: bold; }
        table { width: 100%; border-collapse: collapse; margin-top: 12px; }
        th, td { border-bottom: 1px solid #e5e7eb; padding: 10px; text-align: left; font-size: 13px; vertical-align: top; }
        th { background: #f9fafb; }
        a { color: #1d4ed8; }
      </style>
    </head>
    <body>
      <div class="wrap">
        <h1>Preço de Máquinas Públicas</h1>
        <div class="muted">Consulta inicial com SQLite, coletor modular e fonte seed_demo de segurança.</div>
        <div class="bar">
          <input id="q" placeholder="Ex: retroescavadeira, caminhão pipa, motoniveladora">
          <button onclick="carregar()">Filtrar</button>
          <button class="secondary" onclick="atualizarBase()">Atualizar Base</button>
        </div>
        <div id="status"></div>
        <table>
          <thead><tr><th>Item</th><th>Categoria</th><th>Órgão</th><th>Município</th><th>Valor</th><th>Status</th><th>Fonte</th></tr></thead>
          <tbody id="tbody"></tbody>
        </table>
      </div>
      <script>
        function moeda(v) {
          if (v === null || v === undefined || v === '') return '';
          return 'R$ ' + Number(v).toLocaleString('pt-BR', {minimumFractionDigits: 2, maximumFractionDigits: 2});
        }
        async function carregar() {
          const q = document.getElementById('q').value.trim();
          const url = q ? '/maquinas?q=' + encodeURIComponent(q) : '/maquinas';
          const res = await fetch(url);
          const dados = await res.json();
          const tbody = document.getElementById('tbody');
          tbody.innerHTML = '';
          dados.forEach(d => {
            const fonte = d.source_url ? '<a target="_blank" href="' + d.source_url + '">' + (d.source || 'abrir') + '</a>' : (d.source || '');
            tbody.innerHTML += '<tr>' +
              '<td>' + (d.item_name || '') + '</td>' +
              '<td>' + (d.item_category || '') + '</td>' +
              '<td>' + (d.organ_name || '') + '</td>' +
              '<td>' + (d.municipality || '') + '</td>' +
              '<td>' + moeda(d.amount_brl) + '</td>' +
              '<td>' + (d.status || '') + '</td>' +
              '<td>' + fonte + '</td>' +
              '</tr>';
          });
          document.getElementById('status').innerText = dados.length + ' registro(s) exibido(s).';
        }
        async function atualizarBase() {
          document.getElementById('status').innerText = 'Atualizando base...';
          const res = await fetch('/rodar-fetcher');
          const r = await res.json();
          document.getElementById('status').innerText = 'Recebidos: ' + r.recebidos + ' | Inseridos: ' + r.inseridos + ' | Erros: ' + (r.erros ? r.erros.length : 0);
          await carregar();
        }
        carregar();
      </script>
    </body>
    </html>
    """
