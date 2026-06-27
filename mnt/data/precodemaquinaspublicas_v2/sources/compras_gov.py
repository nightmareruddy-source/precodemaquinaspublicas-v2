from __future__ import annotations

# Fonte preparada para evolução. Mantida segura: se falhar ou endpoint mudar,
# retorna erro sem derrubar o sistema.

def fetch() -> tuple[list[dict], list[str]]:
    return [], ["fonte_compras_gov não ativada: endpoint público de ARP precisa validação antes de produção."]
