# Etiquetas de resistores

Chapinha de **acrílico branco 2 mm** que vai **dentro do ziplock de 7 × 11,4 cm**, com a aba passando pelo zip e ficando para fora. O valor fica na parte da aba que sai do saquinho; as três cores das faixas ficam empilhadas embaixo, entre o topo do saquinho e o zip, e são lidas através do plástico. Série **E12, de 1 Ω a 10 MΩ** (85 valores).

Não tem encaixes, só corte de contorno e gravação, então não depende da calibração de rasgo. Serve também em MDF 3 mm.

![etiqueta no saquinho](preview_etiqueta.png)

## Medidas

| Item | Valor |
|---|---|
| Ziplock | 70 × 114 mm (70 = largura do zip; 100 mm do fundo até o zip) |
| Zip (`ZIP_DESC`, `ZIP_LARG`) | começa 12 mm abaixo do topo, faixa de ~2 mm (medido) |
| Corpo da etiqueta | 45 × 94 mm (centralizado no saquinho, 3 mm abaixo do zip, 3 mm do fundo) |
| Aba | 30 mm de largura, aparece 8 mm acima do saquinho |
| Gravação | valor com 4 mm de altura (fora do saquinho); cores com 1,8 mm, em 3 linhas embaixo (dentro) |
| Etiqueta inteira | 45 × 119 mm |
| Por chapa de 40 × 40 | 24 etiquetas (2 décadas por chapa) |

O script confere que o valor fica todo acima do topo do saquinho e que as cores não chegam na linha do zip.

## Arquivos

- `chapas/chapa_01.svg` … `chapa_04.svg`: todos os 85 valores, em ordem. Veja [`chapas/INDICE.md`](chapas/INDICE.md).
- Sob demanda, só os valores que você precisa (até 24 por chapa):

```bash
python3 projetos/etiquetas_resistores/gerar.py 4k7 10k 220 1M
```

Gera `sob_demanda.svg` (fora do git). Notação: `4R7` = 4,7 Ω, `470` = 470 Ω, `4k7` = 4,7 kΩ, `1M` = 1 MΩ.

**Cores do arquivo:** vermelho = corte, **preto preenchido = gravação** (modo scan/fill), azul tracejado = contorno da chapa (não cortar). Grave primeiro e corte depois, para a peça não se mexer.

![chapa](preview_chapa.png)

## Histórico

- **v1**: aba de 46 × 20 mm visíveis, cores em linha.
- **v2**: acrílico 2 mm; aba menor (36 × 11 mm visíveis), cores empilhadas ao lado do valor.
- **v3**: só o valor fica para fora (aba de 30 × 8 mm visíveis); cores empilhadas embaixo, por trás do plástico.
- **v4**: saquinho medido (114 mm de altura total, 100 mm do fundo até o zip): corpo de 82 → 94 mm, que antes ficava baixo demais. Chapas de 40 × 40.
- **v5**: etiqueta mais estreita: corpo de 60 → 45 mm. Cabem 24 por chapa (4 chapas).

## Limitações

- O zip não fecha em cima da aba (2 mm de acrílico): fica um vão de cada lado dela. Se o saquinho virar, um resistor pode escapar.
- O texto é convertido em contorno (fonte DejaVu Sans Bold), então não depende de fonte instalada no software do laser.

## Pendências

- [x] Medir a distância do topo do saquinho até o zip: 12 mm, igual ao estimado.
- [ ] Testar potência e velocidade de corte e gravação no acrílico 2 mm e anotar em `maquina.md`.
- [ ] Gravação em acrílico **branco** tem pouco contraste (fica branco fosco). Testar numa etiqueta; se não der para ler, preencher com tinta/caneta e limpar o excesso, ou trocar a cor do acrílico.
- [ ] Conferir se as cores com 1,8 mm de altura ficam legíveis.
- [x] Caixa para guardar os saquinhos: [caixa_resistores](../caixa_resistores/).
