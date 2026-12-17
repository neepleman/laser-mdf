# Suporte de peito para MPU6050

Suporte para a placa **GY-521 (MPU6050)**, preso no peito por uma alça de mochila de 30 mm. É feito de **8 camadas planas de acrílico preto 2 mm** empilhadas e presas por 4 parafusos M3. Nada é colado em pé, então não tem como ficar torto.

A alça passa por um canal entre a cobertura e a tampa, por cima da placa, e desliza livre. Quando a alça aperta, ela empurra a base lisa contra o peito.

![camadas](preview_camadas.png)

![corte](preview_corte.png)

## Medidas

| Item | Valor |
|---|---|
| Suporte | 40 × 48 × 16 mm (8 camadas de 2 mm) |
| Bolso da placa | 17 × 21 mm (GY-521 de 16 × 20 mm + 0,5 mm de folga), 6 mm de altura livre |
| Saída dos fios | 12 mm de largura, no lado dos pinos (seta gravada na tampa) |
| Canal da alça | 32 mm de largura (alça de 30 mm) × 2 mm de altura (alça de 1 mm) |
| Ferragem | 4 parafusos M3 × 12 e 4 porcas M3 |

## Camadas

| # | Camada | Função |
|---|---|---|
| 1 | base | lisa, encosta no peito; **colada** na camada 2 (sem parafuso do lado do corpo) |
| 2 | apoio | a placa cola aqui com fita dupla face |
| 3, 4 | bolso | janela da placa + saída dos fios + **bolso sextavado das porcas** (a porca tem 2,4 mm e ocupa as duas camadas) |
| 5 | bolso | janela da placa + saída dos fios: altura extra para os fios soldados e os componentes |
| 6 | cobertura | protege a placa da alça |
| 7 | canal | duas réguas laterais; o vão de 32 mm entre elas é o canal da alça |
| 8 | tampa | fecha o canal; gravação "MPU6050" e a seta dos fios |

## Montagem

1. Cole a base (1) na camada de apoio (2) com cola de acrílico. Use os parafusos passando pelas camadas 2 a 8 como guia de alinhamento. Só essa colagem é obrigatória.
2. Cole a GY-521 com a fita dupla face no meio da camada 2, com os pinos para o lado da saída dos fios.
3. Empilhe as camadas 3, 4 e 5, passando os fios pela saída, e coloque as 4 porcas nos sextavados.
4. Ponha a cobertura (6) e as duas réguas do canal (7), passe a alça entre elas e feche com a tampa (8).
5. Aperte os 4 parafusos M3 × 12 por cima. Eles passam das porcas sem encostar na base.

Mantenha a mesma face de todas as camadas para cima (a face que estava para cima no corte), para a saída dos fios coincidir com a seta da tampa.

## Arquivo

- `corte.svg`: as 9 peças (8 camadas, sendo o canal em duas réguas) num retângulo de 142 × 150 mm, para cortar numa sobra de acrílico preto 2 mm. Vermelho é corte; preto é gravação na tampa.

Não tem rasgo de encaixe, só contornos, furos e bolsos. Por isso pode ser cortado antes da régua do acrílico preto. O furo M3 (3,0 mm desenhado) e o sextavado da porca (5,5 mm entre faces, desenhado) têm folga suficiente mesmo se o kerf do preto for um pouco diferente.

## Histórico

- **v1**: camadas empilhadas no lugar das peças coladas a 90° (a tentativa anterior, desenhada no SolidWorks, ficou torta na colagem).

## Pendências

- [ ] Cortar e conferir: folga da placa no bolso, altura para os fios, alça deslizando.
- [ ] Se o conjunto ficar alto demais: `N_BOLSO = 2` tira 2 mm (sobram 4 mm livres acima da camada 2).
- [ ] Antiderrapante ou conforto no peito (lâmina de silicone ou neoprene embaixo da base)?
