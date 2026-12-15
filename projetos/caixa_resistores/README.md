# Caixa modular de resistores

Caixa de **acrílico branco 2 mm** para os saquinhos das [etiquetas de resistores](../etiquetas_resistores/). Cada módulo guarda **uma década da série E12**: 12 saquinhos em pé, numa fileira. O módulo de 1 MΩ leva também o 10 MΩ, com 13 saquinhos. A década vem **gravada na parede da frente**. Os módulos ficam lado a lado, e a coleção cresce conforme você corta.

> **Não corte antes do teste de dedos.** A v2 foi cortada com os dedos compensados em 0,4 mm (o kerf do teste de rasgo) e os dentes ficaram **apertados, não entraram**. Corte `teste_encaixe/teste_dedos_acrilico2.svg` (compensação de 0,00 a 0,33 mm), me diga qual par fechou justo e eu regenero os arquivos. Ver [`maquina.md`](../../maquina.md).

![módulo](preview_3d.png)

## Medidas

| Item | Valor |
|---|---|
| Módulo (externo) | 134 × 78 × 80 mm (o de 1 MΩ – 10 MΩ tem 144 mm) |
| Interno | 130 × 74 mm (saquinho de 70 mm + 2 mm de folga de cada lado) |
| Altura da parede | 80 mm (o saquinho tem 114 mm; o topo e a aba ficam para fora) |
| Saquinhos por módulo | 12, com até 10 mm cada |
| Módulos por chapa de 40 × 40 | 2 |

Espessura do saquinho: **10 mm** (`BAG_T`, confirmado pelo usuário). Normalmente fica até 8 mm e chega a 15 mm quando está muito cheio. Com saquinhos de 15 mm, cabem 8 por módulo.

## Gravação da frente

A frente tem o valor inicial da década em letra grande (14 mm) e a faixa completa embaixo (ex.: **1 kΩ** e "1 kΩ – 8,2 kΩ").

- No SVG, o texto aparece **de cabeça para baixo**. Isso é proposital: o fundo da parede (o lado com dedos) fica em cima na chapa. Monte com os dedos para baixo e a face gravada para fora, e o texto fica em pé.
- A parede da frente é igual à de trás, só que gravada. As duas encaixam dos dois lados.
- No acrílico **branco** a gravação tem pouco contraste. Se ficar difícil de ler, passe tinta ou caneta permanente na gravação e limpe o excesso com álcool.

## Construção

- Base, 2 paredes longas e 2 curtas, com **encaixe de dedos** nos cantos e no fundo.
- Os dedos são compensados com `KERF_DEDO` do material (`lib/maquina.py`, perfil `ACRILICO2`), calibrado com o teste de dedos, separado do teste de rasgo.
- Com `FILEIRAS = 2`, o script gera um módulo de 2 décadas lado a lado, com divisória no meio e sem gravação.

## Arquivos

- `modulos/modulo_<década>.svg`: um módulo por década (`1`, `10`, `100`, `1k`, `10k`, `100k`, `1M`).
- `chapas/chapa_<a>_<b>.svg`: dois módulos por chapa de 40 × 40, no total de 4 chapas. A última leva só o de 1 MΩ.
- Sob demanda: `python3 projetos/caixa_resistores/gerar.py 1k 100k` gera `sob_demanda.svg` com os módulos dessas décadas (até 2). Esse arquivo não vai para o git.

Os valores que vêm da série E12 (décadas, formatação) estão em `lib/resistores.py`, compartilhados com as etiquetas.

![chapa](preview_chapa.png)

## Histórico

- **v1**: módulo genérico de 12 saquinhos, rasgo provisório de 1,8 mm.
- **v2**: rasgo calibrado (1,6 mm). Cortada: os dedos (compensados em 0,4) **não encaixaram**. Também nesta versão: um arquivo por década com a década gravada na frente; o módulo de 1 MΩ leva o 10 MΩ (13 saquinhos).

## Pendências

- [x] Calibrar o rasgo do acrílico 2 mm: 1,6 mm.
- [x] Gravar a década na parede da frente.
- [ ] Calibrar a compensação dos dedos (`ACRILICO2.KERF_DEDO`) com `teste_encaixe/teste_dedos_acrilico2.svg`. Com 0,4 ficou apertado.
- [ ] Testar potência e velocidade de corte e gravação no acrílico e anotar em `maquina.md`.
- [ ] Unir módulos vizinhos (pinos ou ímãs)?
