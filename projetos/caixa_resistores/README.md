# Caixa modular de resistores

Caixa de **acrílico branco 2 mm** para os saquinhos das [etiquetas de resistores](../etiquetas_resistores/). Cada módulo guarda **uma década da série E12** (12 saquinhos em pé, numa fileira). Os módulos ficam lado a lado e a coleção cresce conforme você corta.

> **Não corte antes de calibrar o acrílico.** O encaixe usa um rasgo de 1,8 mm **provisório**. Corte `teste_encaixe/teste_encaixe_acrilico2.svg`, me diga qual rasgo ficou justo e o arquivo é regenerado.

![módulo](preview_3d.png)

## Medidas

| Item | Valor |
|---|---|
| Módulo (externo) | 134 × 78 × 80 mm |
| Interno | 130 × 74 mm (saquinho de 70 mm + 2 mm de folga de cada lado) |
| Altura da parede | 80 mm (o saquinho tem 100 mm; o topo e a aba ficam para fora) |
| Saquinhos por módulo | 12, com até 10 mm cada |
| Módulos por chapa de 40 × 40 | 2 |

Espessura do saquinho cheio, medida pelo usuário: normalmente até 8 mm, média de 10 mm e até 15 mm quando muito cheio. O projeto usa **10 mm** (`BAG_T`). Com saquinhos de 15 mm, cabem 8 por módulo.

## Construção

- Base, 2 paredes longas e 2 curtas, com **encaixe de dedos** nos cantos e no fundo.
- Os dedos são desenhados com o kerf do material (`lib/maquina.py`, perfil `ACRILICO2`), para encaixar justo.
- `FILEIRAS = 2` gera um módulo de 2 décadas lado a lado, com divisória no meio (como na imagem de referência).

## Arquivos

- `modulo.svg`: 1 módulo.
- `chapa_cheia.svg`: 2 módulos numa chapa de 40 × 40.

![chapa](preview_chapa.png)

## Pendências

- [ ] Calibrar o rasgo do acrílico 2 mm (`ACRILICO2.SLOT_W` em `lib/maquina.py`).
- [ ] Gravar a década na parede da frente (ex.: "1 kΩ – 8,2 kΩ")?
- [ ] Unir módulos vizinhos (pinos ou ímãs)?
