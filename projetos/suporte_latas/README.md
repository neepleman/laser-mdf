# Suporte de latas

Base em X com borda em arco nas quatro pontas, para apoiar uma lata de até **Ø156 mm**. Adaptado de um modelo em acrílico de 4 mm ([`original/acrilico_4mm.svg`](original/acrilico_4mm.svg)) para MDF de 3 mm.

![vista de cima](preview_topo.png)

## Do acrílico para o MDF

| | Acrílico 4 mm (original) | MDF 3 mm (v1) |
|---|---|---|
| Base | 2 peças em "I" cruzadas por rebaixo de 10 × 10 mm de meia espessura | **X numa peça só**, sem rebaixo |
| Borda | R78–R82 (4 mm de largura) | **R78–R84 (6 mm)**: o raio interno não muda |
| Altura da borda | 3 camadas = 12 mm | 3 camadas = **9 mm** (ponta do X + 2 arcos) |
| União das camadas | furos quadrados de 2 mm | **furos redondos para palito de dente** (2 mm) |
| Diâmetro total | 164 mm | 168 mm |

A borda foi alargada porque, com furo de 2 mm numa faixa de 4 mm, sobra 1 mm de parede, e o MDF racha quando o palito entra. Com 6 mm sobram ~2 mm de cada lado.

## Peças

Tudo numa chapa de 30 × 30 (`chapa_1.svg`): 1 base em X e 8 arcos. Pesa ~18 g.

![chapa](preview_chapa.png)

A chapa fica com ~12 cm de sobra embaixo, que dá para usar nos testes de calibração.

## Montagem

1. Cole 2 arcos sobre cada ponta do X, alinhando os furos.
2. Passe um palito de dente por cada furo, atravessando as 3 camadas, e corte rente em cima e embaixo.

## Pendências

- [ ] Calibrar o furo do palito com `teste_encaixe/furo_palito.svg` → `PALITO_FURO` em `lib/maquina.py` (hoje 1,7 mm, provisório).
- [ ] Conferir se o diâmetro interno de 156 mm serve para a lata.
