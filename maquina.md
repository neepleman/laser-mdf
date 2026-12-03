# Máquina e material

Valores usados por todos os projetos. A fonte de verdade para o código é [`lib/maquina.py`](lib/maquina.py); este arquivo guarda o contexto e o histórico.

## Material atual

| Item | Valor | Observação |
|---|---|---|
| Material | MDF 3 mm | espessura real **ainda não medida** (usar paquímetro) |
| Chapa | 30 × 30 cm | área útil ~294 × 294 mm |
| Margem da borda | 3 mm | |
| Distância entre peças | 3 mm | |

## Encaixe

| Item | Valor | Observação |
|---|---|---|
| Rasgo desenhado (`SLOT_W`) | **2,5 mm** | encaixe justo, com pressão de dedo |
| Kerf (`KERF`) | ~0,3 mm (estimado) | kerf = espessura real − 2,5 |
| Folga no comprimento do rasgo (`SLOT_CLR`) | 0,2 mm | |

## Arquivo de corte

- SVG em milímetros.
- **Vermelho `#FF0000`, traço 0,1 mm** = corte.
- **Azul `#0000FF`** = contorno da chapa / gravação. Não cortar: desativar a camada ou deixar como referência.

## Máquina

_A preencher: modelo do laser, potência/velocidade/passadas usadas para cortar MDF 3 mm, software (LightBurn, RDWorks…)._

## Histórico de calibração

| Data | Teste | Resultado |
|---|---|---|
| 2026-12-03 | régua com rasgos de 2,6 a 3,3 mm | 2,6 ainda ficou um pouco largo → **2,5 mm** escolhido. Kerf ajustado de 0,15 para ~0,3 (estimativa). |

### Como recalibrar

1. `python3 teste_encaixe/gerar.py` (gera rasgos centrados no `SLOT_W` atual; dá para passar a largura inicial como argumento).
2. Corte `teste_encaixe/teste_encaixe.svg` no material novo.
3. Enfie a borda de uma sobra em cada rasgo; o mais justo que entra com pressão de dedo é o novo `SLOT_W`.
4. Atualize `lib/maquina.py`, esta tabela, e rode de novo o `gerar.py` dos projetos.
