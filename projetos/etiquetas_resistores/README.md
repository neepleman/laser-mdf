# Etiquetas de resistores

Chapinha de **acrílico 2 mm** que vai **dentro do ziplock de 7 × 10 cm**, com a aba passando pelo zip e ficando para fora. Na aba vão gravados o valor e, ao lado, as três cores das faixas empilhadas. Série **E12, de 1 Ω a 10 MΩ** (85 valores).

Não tem encaixes, só corte de contorno e gravação, então não depende da calibração de rasgo. Serve também em MDF 3 mm.

![etiqueta no saquinho](preview_etiqueta.png)

## Medidas

| Item | Valor |
|---|---|
| Ziplock | 70 × 100 mm (70 = largura do zip) |
| Linha do zip (`ZIP_DESC`) | 12 mm abaixo do topo, **estimado: medir no seu saquinho** |
| Corpo da etiqueta | 60 × 82 mm (2 mm de folga de cada lado, 3 mm abaixo do zip) |
| Aba | 36 mm de largura, aparece 11 mm acima do saquinho |
| Gravação | valor com 3,6 mm de altura; cores com 1,6 mm, em 3 linhas |
| Etiqueta inteira | 60 × 108 mm |
| Por chapa de 30 × 30 | 8 etiquetas |

Toda a gravação fica nos 11 mm da aba que aparecem acima do saquinho.

## Arquivos

- `chapas/chapa_01.svg` … `chapa_11.svg`: todos os 85 valores, em ordem. Veja [`chapas/INDICE.md`](chapas/INDICE.md).
- Sob demanda, só os valores que você precisa (até 8 por chapa):

```bash
python3 projetos/etiquetas_resistores/gerar.py 4k7 10k 220 1M
```

Gera `sob_demanda.svg` (fora do git). Notação: `4R7` = 4,7 Ω, `470` = 470 Ω, `4k7` = 4,7 kΩ, `1M` = 1 MΩ.

**Cores do arquivo:** vermelho = corte, **preto preenchido = gravação** (modo scan/fill), azul tracejado = contorno da chapa (não cortar). Grave primeiro e corte depois, para a peça não se mexer.

![chapa](preview_chapa.png)

## Histórico

- **v1**: aba de 46 × 20 mm visíveis, cores em linha.
- **v2**: acrílico 2 mm; aba menor (36 × 11 mm visíveis), cores empilhadas ao lado do valor.

## Limitações

- O zip não fecha em cima da aba (2 mm de acrílico): fica um vão de cada lado dela. Se o saquinho virar, um resistor pode escapar.
- O texto é convertido em contorno (fonte DejaVu Sans Bold), então não depende de fonte instalada no software do laser.

## Pendências

- [ ] Medir a distância do topo do saquinho até o zip e ajustar `ZIP_DESC`.
- [ ] Testar potência e velocidade de corte e gravação no acrílico 2 mm e anotar em `maquina.md`.
- [ ] Conferir se as cores com 1,6 mm de altura ficam legíveis gravadas no acrílico.
- [ ] Caixa para guardar os saquinhos (próximo passo).
