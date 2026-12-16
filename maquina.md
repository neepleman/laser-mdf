# Máquina e material

Valores usados por todos os projetos. A fonte de verdade para o código é [`lib/maquina.py`](lib/maquina.py); este arquivo guarda o contexto e o histórico.

## Material atual

| Item | Valor | Observação |
|---|---|---|
| Material | MDF 3 mm | espessura real **ainda não medida** (usar paquímetro) |
| Chapa | 30 × 30 cm | área útil ~294 × 294 mm |
| Margem da borda | 3 mm | |
| Distância entre peças | 3 mm | |

## Acrílico 2 mm

Acrílico **branco**, chapa de **40 × 40 cm**. Perfil `ACRILICO2` em `lib/maquina.py`, calibrado em 2026-12-15. Os valores da seção MDF abaixo (rasgo, kerf, furo de palito) **não valem para o acrílico**.

| Item | Valor | Observação |
|---|---|---|
| Rasgo desenhado (`SLOT_W`) | **1,6 mm** | entrou justo; foi o menor da régua, então não há teste abaixo disso |
| Kerf (`KERF`) | ~0,4 mm (estimado) | kerf = espessura − 1,6, com espessura **nominal** de 2,0 mm (não medida) |
| Compensação dos dedos (`KERF_DEDO`) | **0,18 mm** | par 0,18 da régua de dedos encaixou (0,4 ficava apertado) |

Teste de rasgo: `teste_encaixe/teste_encaixe_acrilico2.svg` (1,6 a 2,3 mm), gerado com `python3 teste_encaixe/gerar.py 1.6 acrilico2`.

**Rasgo e dedos se calibram separadamente.** A caixa com dedos compensados pelo kerf do rasgo (0,4) não encaixou. Por isso cada material tem também um `KERF_DEDO`, medido com o teste de dedos.

Gravação em acrílico branco tem pouco contraste: testar antes e, se precisar, preencher com tinta.

| Item | Valor |
|---|---|
| Corte | _a preencher_ |
| Gravação | _a preencher_ |

## Acrílico preto (caixa de eletrônica)

Perfis `ACRILICO2_PRETO` e `ACRILICO4` em `lib/maquina.py`. **Sem calibração ainda.**

- O **preto 2 mm** começa com os valores do branco (rasgo de 1,6 mm). O preto absorve o laser de outro jeito e pode cortar diferente.
- O **4 mm** tem rasgo, kerf e bolso da porca provisórios.

| Item | Valor provisório | Teste |
|---|---|---|
| Rasgo no preto 2 mm para parede de 2 mm (`ACRILICO2_PRETO.SLOT_W`) | 1,6 mm | `teste_acrilico2_preto.svg`, rasgos de 1,4 a 1,9 |
| Rasgo no 2 mm para chapa de 4 mm (`ACRILICO4.RASGO_NO_2MM`) | 3,6 mm | mesma régua, rasgos de 3,3 a 4,0, usando a aba da régua de 4 mm |
| Furo de passagem M3 (`FURO_M3`) | 3,0 mm desenhado | mesma régua, furos de 2,8 / 3,0 / 3,2 |
| Bolso da porca M3 no 4 mm (`ACRILICO4.PORCA_M3`) | 5,5 × 2,4 mm | `teste_acrilico4.svg`, de 5,1 a 5,8 (altura = largura − 3,1) |

Gerar as réguas: `python3 teste_encaixe/teste_caixa_eletronica.py`.

## Encaixe (MDF 3 mm)

| Item | Valor | Observação |
|---|---|---|
| Rasgo desenhado (`SLOT_W`) | **2,5 mm** | encaixe justo, com pressão de dedo |
| Kerf (`KERF`) | ~0,3 mm (estimado) | kerf = espessura real − 2,5 |
| Folga no comprimento do rasgo (`SLOT_CLR`) | 0,2 mm | |
| Furo para palito de dente de 2 mm (`PALITO_FURO`) | **1,8 mm** | palito entra bem justo |

## Arquivo de corte

- SVG em milímetros.
- **Vermelho `#FF0000`, traço 0,1 mm** = corte.
- **Preto `#000000` preenchido** = gravação (modo scan/fill). Gravar antes de cortar.
- **Azul `#0000FF`** = contorno da chapa / referência. Não cortar: desativar a camada ou deixar como referência.

## Máquina

_A preencher: modelo do laser, potência/velocidade/passadas usadas para cortar MDF 3 mm, potência/velocidade para gravar, software (LightBurn, RDWorks…)._

## Histórico de calibração

| Data | Teste | Resultado |
|---|---|---|
| 2026-12-03 | régua com rasgos de 2,6 a 3,3 mm | 2,6 ainda ficou um pouco largo → **2,5 mm** escolhido. Kerf ajustado de 0,15 para ~0,3 (estimativa). |
| 2026-12-03 | régua com furos de 1,4 a 2,1 mm, palito de dente de madeira (~2 mm) | 1,8 entrou bem justo → **1,8 mm** escolhido. |
| 2026-12-15 | acrílico branco 2 mm: régua com rasgos de 1,6 a 2,3 mm | 1,6 entrou justo → **1,6 mm** (`ACRILICO2.SLOT_W`). Kerf estimado ~0,4. |
| 2026-12-15 | acrílico branco 2 mm: caixa de resistores v2, dedos compensados com 0,4 | **dentes apertados, não entraram** → o valor certo é menor que 0,4; criado o teste de dedos (`KERF_DEDO`), de 0,00 a 0,33 |
| 2026-12-16 | acrílico branco 2 mm: régua de dedos de 0,00 a 0,33 (passo 0,03) | o par **0,18** encaixou → `ACRILICO2.KERF_DEDO = 0,18` |

### Como calibrar o furo do palito

1. `python3 teste_encaixe/furo_palito.py` (furos de 1,4 a 2,1 mm).
2. Corte e empurre um palito de dente em cada furo.
3. O menor furo em que o palito entra apertado, sem rachar o MDF, é o `PALITO_FURO`.

### Como calibrar os dedos (caixas)

1. `python3 teste_encaixe/teste_dedos.py acrilico2` (ou `mdf3`): 12 pares com 5 dedos de 10 mm, compensação de 0,00 a 0,33 mm (passo 0,03; dá para mudar início e passo nos argumentos), gravada em cada peça.
2. Encaixe cada par em L, como o canto da caixa. Número **maior** = mais apertado.
3. O par que fecha justo, com pressão de dedo, dá o `KERF_DEDO`. Se o melhor estiver numa ponta da régua, rode de novo com outro início: `python3 teste_encaixe/teste_dedos.py acrilico2 0.3 0.02`.
4. Atualize o perfil em `lib/maquina.py` (`KERF_DEDO=..., dedo_calibrado=True`), esta tabela, e rode o `gerar.py` da caixa.

### Como recalibrar o rasgo

1. `python3 teste_encaixe/gerar.py` (gera rasgos centrados no `SLOT_W` atual; dá para passar a largura inicial como argumento).
2. Corte `teste_encaixe/teste_encaixe.svg` no material novo.
3. Enfie a borda de uma sobra em cada rasgo; o mais justo que entra com pressão de dedo é o novo `SLOT_W`.
4. Atualize `lib/maquina.py`, esta tabela, e rode de novo o `gerar.py` dos projetos.
