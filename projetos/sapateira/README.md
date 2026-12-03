# Sapateira modular

Módulo para guardar **2 pares de tênis empilhados** numa prateleira de estante, em MDF 3 mm.

![vista lateral](preview_lateral.png)

## Medidas

| Item | Valor |
|---|---|
| Vão da estante | 32 cm de altura × 30 cm de profundidade |
| Largura interna do módulo | 25 cm (2 pés de ~11 cm + folga) |
| Profundidade do módulo | 28 cm |
| Inclinação das prateleiras | 12° |
| Nível de cima | 16 cm (com 15, o cano do Sk8-Hi encostava) |
| Batente frontal | 2,0 cm embaixo, 2,8 cm em cima |
| Chapas por módulo | 4 (30 × 30 cm) |
| Peso aproximado | ~485 g |

Calçado de referência: Vans Sk8-Hi (11 cm de largura por pé, 13 cm de altura, tamanho 40).

## Peças por chapa

| Chapa | Peças |
|---|---|
| `chapa_1.svg` | lateral + travessa traseira |
| `chapa_2.svg` | lateral + travessa traseira |
| `chapa_3.svg` | prateleira de baixo + batente de baixo |
| `chapa_4.svg` | prateleira de cima + batente de cima |

![chapas](preview_chapas.png)

## Montagem

1. Encaixe os batentes e as travessas nas prateleiras.
2. Encaixe as prateleiras numa lateral e feche com a outra.
3. Passe cola branca nas abas (em 3 mm, só o encaixe pode deixar as laterais abrirem).
4. Lixe as abas que passam 0,5 mm da face externa.
5. Para unir módulos vizinhos: parafuso M4 × 12 mm com porca borboleta nos 4 furos de 4,2 mm.

## Histórico

- **v1**: lateral cheia; prateleiras com batente em "L" e travessa traseira; nível de cima recuado para o cano do tênis de baixo passar.
- **v2**: lateral em esqueleto (−45% de MDF) com arco embaixo; cantos arredondados.
- **v3**: estrutura em X entre os andares (a faixa de cima estava em balanço); 4 furos de união; rasgos recalibrados para 2,5 mm.

Ideias de referência: inclinação suave com batente que segura o calcanhar; rasgos inclinados nas laterais; um compartimento por par.

## Pendências

- [ ] Medir a espessura real do MDF e recalcular o kerf (ver [`maquina.md`](../../maquina.md)).
- [ ] Cortar a `chapa_3` primeiro e conferir o encaixe batente → prateleira.
- [ ] Parafuso de união: M4 (furo 4,2) ou Chicago 5 mm (furo 5,2) → `HOLE_D`.
- [ ] Tirar o degrauzinho na frente da lateral, embaixo da faixa de cima.
- [ ] Abas rentes (`PROT = 0`) ou passando 0,5 mm para lixar.
