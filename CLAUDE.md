# laser-mdf

Projetos de corte a laser em MDF 3 mm e acrílico (branco 2 mm, preto 2 mm e 4 mm). O usuário fala português; responda em português.

- Valores da máquina e do material ficam **só** em `lib/maquina.py` (código) e `maquina.md` (contexto + histórico). Nunca copie esses valores para dentro dos projetos: importe de `lib.maquina`. Cada material tem um perfil (`MDF3`, `ACRILICO2`, `ACRILICO2_PRETO`, `ACRILICO4`); os valores soltos do topo são do MDF 3 mm.
- Material sem calibração (`calibrado=False`): avise o usuário e marque o projeto como "não cortar antes do teste".
- Peças precisam caber na chapa do material (MDF 30 × 30, acrílico 40 × 40) com as margens de `lib/maquina.py`; use `lib.encaixes.check(nome, geoms, sheet)` em toda chapa gerada.
- Rasgos e abas sempre com compensação de kerf (`slot_len`, `tab_len`, `SLOT_W`). Encaixes de dedos usam `MAT.KERF_DEDO`, calibrado à parte (`teste_encaixe/teste_dedos.py`); com `dedo_calibrado=False`, a caixa é "não cortar antes do teste".
- Cada projeto em `projetos/<nome>/`, com `gerar.py`, SVGs, previews e um `README.md` com medidas, montagem, histórico de versões e pendências. Atualize o README e a tabela de projetos do `README.md` raiz a cada versão.
- Depois de gerar, confira os previews (`preview_*.png`) antes de mostrar ao usuário.
- Resultado de um teste de corte novo → atualize a tabela "Histórico de calibração" em `maquina.md`.
