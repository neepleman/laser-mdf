# Caixa padrão para eletrônica

Caixa em **acrílico preto brilhante**, no formato de **retângulo com cantos chanfrados**: a versão reta da caixa antiga, que tinha cantos curvos de acrílico e estrutura impressa em 3D. Esta versão não tem impressão 3D.

Fase atual: **arquivos de corte v1, aguardando as réguas de teste.**

> **Não corte a caixa antes das réguas.** O acrílico 4 mm é material novo, e o preto 2 mm pode cortar diferente do branco que já foi calibrado. Corte primeiro `teste_encaixe/teste_acrilico2_preto.svg` (no preto 2 mm) e `teste_encaixe/teste_acrilico4.svg` (no 4 mm), e me passe os resultados.

![caixa](preview_3d.png)

## Conceito

- **Estrutura sanduíche.** Fundo e tampa com 4 mm, sobrando 3 mm além das paredes. Cada um é feito de **2 camadas de acrílico 2 mm coladas**:
  - a de dentro tem os rasgos onde entram as abas;
  - a de fora é lisa.

  Por fora só aparecem acrílico e as cabeças dos parafusos. A camada de dentro é 1 mm menor, o que esconde a emenda e faz uma linha de sombra fina na borda.
- **Paredes.** São 8 peças de acrílico **2 mm**: 4 lados e 4 diagonais. Cada uma tem abas que entram em rasgos do fundo e da tampa.
- **Quinas.** Todas são chanfradas a **22,5°** em cada borda; os dois chanfros fecham os 45° do canto. Como todo canto vira 45°, um só gabarito serve para todas as peças.
- **Fixação sem espaçadores.** Atrás de cada diagonal há uma **nervura vertical de acrílico 4 mm**, encaixada no fundo e na tampa. Fundo e tampa são parafusados nelas com **parafuso M3 × 16 + porca M3** presa num "T" cortado na nervura (rasgo do parafuso + bolso da porca). É a **tampa parafusada**: para abrir, solte 4 parafusos.
- **Paredes presas por rasgos escondidos.** As abas das paredes e das nervuras têm 2 mm e atravessam só a camada de dentro. A camada de fora cobre tudo. O resultado é o mesmo de um rebaixo, mas sem depender da profundidade do corte. Com a tampa apertada, as paredes não saem: o rasgo segura para os lados e a tampa segura para cima. As nervuras também apoiam as diagonais por dentro.
- **Acabamento.** O chanfro come só ~0,8 mm da face de dentro do acrílico de 2 mm. A face de fora fica com a medida cheia.

![explodida](preview_explodida.png)

## Medidas (modelo)

| Item | Valor |
|---|---|
| Fundo e tampa | 180 × 140 mm, chanfro de 15 mm nos cantos |
| Altura | 78 mm (paredes de 70 mm + 2 × 4 mm), **a confirmar** |
| Lados (face de fora) | 147,5 mm e 107,5 mm |
| Diagonais (face de fora) | 18,7 mm |
| Nervuras | 4 × (22 × 70 mm + abas), acrílico 4 mm |
| Ferragem | 8 parafusos M3 × 16 + 8 porcas M3 (4 na tampa, 4 no fundo) |

![planta](preview_planta.png)

![nervura](preview_nervura.png)

A porca M3 mede 6,35 mm entre as pontas, mais que os 4 mm da nervura. Por isso ela sobra um pouco para os lados do bolso, o que é normal nesse tipo de encaixe e fica escondido dentro da caixa.

## Arquivos de corte

| Arquivo | Material | Peças |
|---|---|---|
| `corte/chapa_2mm_1.svg` | acrílico preto 2 mm, 40 × 40 | 2 camadas de fora (com furos M3), 2 camadas de dentro (com rasgos), 4 paredes |
| `corte/chapa_2mm_2.svg` | acrílico preto 2 mm (sobra de ~31 × 8 cm) | as outras 4 paredes |
| `corte/nervuras_4mm.svg` | acrílico 4 mm (sobra de ~11 × 8 cm) | 4 nervuras |

- As paredes saem com a **largura da face de fora**, já compensadas pelo kerf. O chanfro é lixado depois, só pela face de dentro.
- As paredes são simétricas, então qualquer face pode ficar para fora. Escolha a face mais bonita e mantenha o filme protetor até o fim.
- **Ferragem:** 8 parafusos M3 × 16 (cabeça abaulada), 8 porcas M3 e 4 pés de borracha, que ficam mais altos que as cabeças dos parafusos embaixo.

## Montagem

1. Lixe os chanfros de 22,5° nas duas bordas verticais de cada parede, com o gabarito.
2. Cole cada camada de dentro na sua camada de fora, alinhando pelos furos (sobra 1 mm em volta). Fica uma para o fundo e outra para a tampa.
3. Coloque as porcas nos bolsos das nervuras.
4. Encaixe as 4 nervuras e as 8 paredes nos rasgos do fundo.
5. Ponha a tampa e aperte os 8 parafusos (4 em cima, 4 embaixo).

## Gabarito do chanfro

O laser não corta inclinado, mas corta qualquer ângulo de perfil com precisão. Por isso o gabarito é um **trenó de lixar** feito de camadas cortadas no laser (MDF 3 mm, que já está calibrado):

- a parede fica presa numa face inclinada de 22,5°;
- a borda encosta numa lixa colada num vidro ou numa placa plana;
- você desliza o trenó até um batente.

Há uma alternativa com a micro retífica na base, se ela inclinar e tiver um tambor de lixa.

## Pendências

- [x] Altura de 78 mm e chanfro de 15 mm confirmados.
- [x] Sem espaçadores: nervuras com parafuso M3 + porca no "T".
- [x] Por fora só acrílico e parafusos: fundo e tampa em 2 camadas de 2 mm coladas.
- [ ] Rebaixo por gravação (opcional, no futuro): régua de profundidade para ver se dá para controlar.
- [x] Nervuras em acrílico 4 mm.
- [ ] Definir os recortes: conectores, botões, ventilação e a furação das placas no fundo.
- [ ] Cortar as réguas (`teste_encaixe/teste_acrilico2_preto.svg` e `teste_acrilico4.svg`) e atualizar `ACRILICO2_PRETO`, `ACRILICO4` e `FURO_M3` em `lib/maquina.py`. **Não cortar a caixa antes.**
- [ ] Gabarito de chanfro de 22,5°.
- [x] Arquivos de corte v1 (valores provisórios até as réguas).
