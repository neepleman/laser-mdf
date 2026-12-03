# laser-mdf

Projetos de corte a laser em MDF 3 mm. O usuário fala português; responda em português.

- Valores da máquina e do material ficam **só** em `lib/maquina.py` (código) e `maquina.md` (contexto + histórico). Nunca copie esses valores para dentro dos projetos: importe de `lib.maquina`.
- Peças precisam caber na chapa de 30 × 30 cm com as margens de `lib/maquina.py`; use `lib.encaixes.check` em toda chapa gerada.
- Rasgos e abas sempre com compensação de kerf (`slot_len`, `tab_len`, `SLOT_W`).
- Cada projeto em `projetos/<nome>/`, com `gerar.py`, SVGs, previews e um `README.md` com medidas, montagem, histórico de versões e pendências. Atualize o README e a tabela de projetos do `README.md` raiz a cada versão.
- Depois de gerar, confira os previews (`preview_*.png`) antes de mostrar ao usuário.
- Resultado de um teste de corte novo → atualize a tabela "Histórico de calibração" em `maquina.md`.
