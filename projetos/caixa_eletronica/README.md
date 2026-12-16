# Caixa padrão para eletrônica

Caixa em **acrílico preto brilhante**, no formato de **retângulo com cantos chanfrados**: a versão reta da caixa antiga, que tinha cantos curvos de acrílico e estrutura impressa em 3D. Esta versão não tem impressão 3D.

Fase atual: **modelo em imagem**. Os arquivos de corte, o gabarito de chanfro e as réguas de calibração do acrílico 4 mm vêm depois de aprovar o modelo.

![caixa](preview_3d.png)

## Conceito

- **Estrutura sanduíche.** Fundo e tampa em acrílico **4 mm**, sobrando 3 mm além das paredes.
- **Paredes.** São 8 peças de acrílico **2 mm**: 4 lados e 4 diagonais. Cada uma tem abas que entram em rasgos do fundo e da tampa.
- **Quinas.** Todas são chanfradas a **22,5°** em cada borda; os dois chanfros fecham os 45° do canto. Como todo canto vira 45°, um só gabarito serve para todas as peças.
- **Fixação.** 4 colunas M3 por dentro, perto das diagonais (espaçadores ou barra roscada), prendem a tampa. É a **tampa parafusada**: para abrir, solte 4 parafusos.
- **Acabamento.** O chanfro come só ~0,8 mm da face de dentro do acrílico de 2 mm. A face de fora fica com a medida cheia.

![explodida](preview_explodida.png)

## Medidas (modelo)

| Item | Valor |
|---|---|
| Fundo e tampa | 180 × 140 mm, chanfro de 15 mm nos cantos |
| Altura | 78 mm (paredes de 70 mm + 2 × 4 mm), **a confirmar** |
| Lados (face de fora) | 147,5 mm e 107,5 mm |
| Diagonais (face de fora) | 18,7 mm |
| Colunas M3 | 70 mm (ex.: espaçadores de 35 + 35 mm) |

![planta](preview_planta.png)

## Gabarito do chanfro

O laser não corta inclinado, mas corta qualquer ângulo de perfil com precisão. Por isso o gabarito é um **trenó de lixar** feito de camadas cortadas no laser (MDF 3 mm, que já está calibrado):

- a parede fica presa numa face inclinada de 22,5°;
- a borda encosta numa lixa colada num vidro ou numa placa plana;
- você desliza o trenó até um batente.

Há uma alternativa com a micro retífica na base, se ela inclinar e tiver um tambor de lixa.

## Pendências

- [ ] Confirmar a altura (78 mm no modelo) e o tamanho do chanfro (15 mm).
- [ ] Definir os recortes: conectores, botões, ventilação e a furação das placas no fundo.
- [ ] Perfil `ACRILICO4` em `lib/maquina.py` e réguas de rasgo para o acrílico 4 mm, com o rasgo para as abas das paredes de 2 mm. **Não cortar antes do teste.**
- [ ] Gabarito de chanfro de 22,5°.
- [ ] Arquivos de corte.
