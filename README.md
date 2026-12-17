# laser-mdf

Projetos paramétricos de corte a laser (MDF 3 mm e acrílico 2 mm), gerados por scripts Python.

Cada projeto gera os SVGs de corte já distribuídos nas chapas de 30 × 30 cm, mais imagens de prévia. Os valores da máquina e do material ficam centralizados, então uma recalibração vale para todos os projetos.

## Estrutura

```
maquina.md              calibração da máquina e do material (contexto e histórico)
lib/maquina.py          os mesmos valores, usados pelo código (perfis MDF3 e ACRILICO2)
lib/encaixes.py         arredondamento, rasgos/abas com kerf, dedos de caixa, texto em contorno, nesting, conferência de chapa, SVG
lib/resistores.py       série E12, código de cores e formatação de valores (etiquetas e caixa)
teste_encaixe/          réguas de calibração: largura dos rasgos, dedos de caixa e furo do palito
projetos/<nome>/        gerar.py + SVGs de corte + previews + README com decisões
```

## Uso

```bash
pip install -r requirements.txt
```

```bash
python3 projetos/sapateira/gerar.py
```

```bash
python3 teste_encaixe/gerar.py
```

```bash
python3 teste_encaixe/furo_palito.py
```

```bash
python3 teste_encaixe/teste_dedos.py acrilico2
```

```bash
python3 teste_encaixe/teste_caixa_eletronica.py
```

## Projetos

| Projeto | Versão | Chapas | Status |
|---|---|---|---|
| [Sapateira modular](projetos/sapateira/) | v3 | 4 por módulo | pronto para o primeiro corte |
| [Suporte de latas](projetos/suporte_latas/) | v1 | 1 | pronto para o primeiro corte |
| [Etiquetas de resistores](projetos/etiquetas_resistores/) (acrílico 2 mm) | v5 | 5 (18 por chapa 40×40) ou sob demanda | saquinho medido (114 mm); falta teste de gravação |
| [Caixa modular de resistores](projetos/caixa_resistores/) (acrílico 2 mm) | v3 | 4 (2 módulos por chapa, 1 por década) | pronto para cortar (dedos calibrados em 0,18) |
| [Caixa padrão para eletrônica](projetos/caixa_eletronica/) (acrílico preto 4 + 2 mm) | v1 | 2 chapas 2 mm + nervuras 4 mm | **pausado**; aguardando réguas (acrílico preto 2 mm e 4 mm) |
| [Suporte de peito MPU6050](projetos/suporte_mpu6050/) (acrílico preto 2 mm) | v1 | 1 sobra de 142 × 150 mm | pronto para cortar (só furos e bolsos, sem rasgo) |
