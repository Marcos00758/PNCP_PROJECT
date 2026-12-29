# Avaliação manual dos rankings de similaridade

Fonte: saída salva da célula de execução **54** de `02_deteccao_anomalias.ipynb`, consultada em 29/12/2026.
Escopo: 3 métodos × 3 descrições × 10 candidatos = **90 posições**, com **55 candidatos distintos**; a comparação do texto consigo mesmo foi removida.
Os rótulos dos candidatos abaixo foram abreviados; posição e score permitem localizar a descrição completa na saída original.

## Critério de classificação

- **S — semelhantes:** mesma família específica de produto. Apresentação, material, número ou embalagem podem variar; não significa produto idêntico ou preço diretamente comparável.
- **D — diferentes:** outro produto ou função principal; compartilhar a área de uso, acessórios ou linguagem administrativa não basta.
- **N — não tem como saber:** descrição insuficiente para identificar a apresentação/finalidade relevante.
- Classificação qualitativa pelo conteúdo textual, sem usar o score como regra ou consultar catálogo externo. É uma avaliação exploratória, não um padrão-ouro validado.
- Sabões de coco em barra/líquidos e sabão em pedra foram considerados semelhantes por família, com ressalva de apresentação. Saponáceo foi separado por tipo/formulação abrasiva.
- Lâminas nº 15C e nº 24 são semelhantes à lâmina nº 11 por família, mas não equivalentes; cabo de bisturi é outro produto.
- “Sabão pasta” identifica a família e apresentação do alvo, mas omite finalidade detalhada e embalagem. “Café” isolado não esclarece se é pó, grão, solúvel ou bebida: N.

## Contagens por método e descrição

| Método | Alvo | Semelhantes | Diferentes | Não tem como saber |
| --- | --- | ---: | ---: | ---: |
| Padrão: palavras isoladas | Sabão em pasta | 4 | 6 | 0 |
| Padrão: palavras isoladas | Lâmina de bisturi nº 11 | 2 | 8 | 0 |
| Padrão: palavras isoladas | Café torrado e moído, 500 g | 1 | 8 | 1 |
| Unigramas + bigramas | Sabão em pasta | 3 | 7 | 0 |
| Unigramas + bigramas | Lâmina de bisturi nº 11 | 1 | 9 | 0 |
| Unigramas + bigramas | Café torrado e moído, 500 g | 1 | 8 | 1 |
| Caracteres: `char_wb`, 3 a 5 | Sabão em pasta | 3 | 7 | 0 |
| Caracteres: `char_wb`, 3 a 5 | Lâmina de bisturi nº 11 | 2 | 8 | 0 |
| Caracteres: `char_wb`, 3 a 5 | Café torrado e moído, 500 g | 1 | 8 | 1 |

| Método | Semelhantes / 30 | Diferentes / 30 | Incertos / 30 | Proporção de semelhantes |
| --- | ---: | ---: | ---: | ---: |
| Padrão | 7 | 22 | 1 | 23,3% |
| Unigramas + bigramas | 5 | 24 | 1 | 16,7% |
| Caracteres | 6 | 23 | 1 | 20,0% |

As proporções são descritivas desta amostra; cada posição é contada, inclusive quando o mesmo candidato reaparece em métodos diferentes. Não medem recall nem desempenho geral.

## Auditoria: sabão em pasta para brilho, sachê de 500 g

Alvo destinado a cozinhas, pratarias e cromados, com exigência de registro sanitário no texto.

| Método | Posição | Candidato abreviado | Score | Classe |
| --- | ---: | --- | ---: | --- |
| Padrão | 1 | Sabão de coco em barra, 5 × 200 g | 0.389937 | S |
| Padrão | 2 | Sabão de coco líquido, 2 litros | 0.389053 | S |
| Padrão | 3 | Amaciante, 5 litros | 0.350326 | D |
| Padrão | 4 | Querosene, 1 litro | 0.343633 | D |
| Padrão | 5 | Álcool líquido 92,8 INPM, 1 litro | 0.311116 | D |
| Padrão | 6 | Sabão em pedra glicerinado, 5 × 200 g | 0.289856 | S |
| Padrão | 7 | Sabão pasta | 0.282559 | S |
| Padrão | 8 | Desinfetante de uso geral, 5 litros | 0.280439 | D |
| Padrão | 9 | Removedor de ceras, 5 litros | 0.275468 | D |
| Padrão | 10 | Álcool gel 70%, 500 ml | 0.263790 | D |
| Unigramas + bigramas | 1 | Sabão de coco líquido, 2 litros | 0.291599 | S |
| Unigramas + bigramas | 2 | Sabão de coco em barra, 5 × 200 g | 0.283589 | S |
| Unigramas + bigramas | 3 | Amaciante, 5 litros | 0.261893 | D |
| Unigramas + bigramas | 4 | Querosene, 1 litro | 0.248661 | D |
| Unigramas + bigramas | 5 | Álcool líquido 92,8 INPM, 1 litro | 0.225801 | D |
| Unigramas + bigramas | 6 | Shampoo infantil, 200 ml | 0.208323 | D |
| Unigramas + bigramas | 7 | Removedor de ceras, 5 litros | 0.207046 | D |
| Unigramas + bigramas | 8 | Desinfetante de uso geral, 5 litros | 0.206310 | D |
| Unigramas + bigramas | 9 | Sabão em pedra glicerinado, 5 × 200 g | 0.204872 | S |
| Unigramas + bigramas | 10 | Saponáceo líquido cremoso abrasivo, cerca de 300 ml | 0.202490 | D |
| Caracteres | 1 | Sabão de coco em barra, 5 × 200 g | 0.421375 | S |
| Caracteres | 2 | Sabão de coco líquido, 2 litros | 0.391085 | S |
| Caracteres | 3 | Álcool líquido 92,8 INPM, 1 litro | 0.389234 | D |
| Caracteres | 4 | Amaciante, 5 litros | 0.384288 | D |
| Caracteres | 5 | Querosene, 1 litro | 0.363807 | D |
| Caracteres | 6 | Álcool gel 70%, 500 ml | 0.346624 | D |
| Caracteres | 7 | Sabão em pedra glicerinado, 5 × 200 g | 0.341455 | S |
| Caracteres | 8 | Limpador multiuso, 5 litros | 0.331159 | D |
| Caracteres | 9 | Removedor de ceras, 5 litros | 0.313090 | D |
| Caracteres | 10 | Limpador ácido para pisos, 5 litros | 0.312698 | D |

## Auditoria: lâmina de bisturi nº 11, caixa com 100 unidades

Alvo de aço inoxidável, esterilizado e embalado individualmente.

| Método | Posição | Candidato abreviado | Score | Classe |
| --- | ---: | --- | ---: | --- |
| Padrão | 1 | Lâmina de bisturi nº 15C, inox, caixa com 100 | 0.911479 | S |
| Padrão | 2 | Cabo de bisturi | 0.179044 | D |
| Padrão | 3 | Agulha hipodérmica 13 × 4,5 | 0.157339 | D |
| Padrão | 4 | Lâmina de bisturi nº 24, aço carbono | 0.148540 | S |
| Padrão | 5 | Tesoura de uso geral, mínimo 15 cm | 0.142398 | D |
| Padrão | 6 | Tira reagente de glicemia | 0.122201 | D |
| Padrão | 7 | Tesoura de picotar 8½ | 0.121291 | D |
| Padrão | 8 | Luva cirúrgica estéril nº 08 | 0.119993 | D |
| Padrão | 9 | Cabeçote/mufla de alumínio, 4 polegadas | 0.119110 | D |
| Padrão | 10 | Estante de aço | 0.117753 | D |
| Unigramas + bigramas | 1 | Lâmina de bisturi nº 15C, inox, caixa com 100 | 0.874951 | S |
| Unigramas + bigramas | 2 | Agulha hipodérmica 13 × 4,5 | 0.134430 | D |
| Unigramas + bigramas | 3 | Cabeçote/mufla de alumínio, 4 polegadas | 0.085947 | D |
| Unigramas + bigramas | 4 | Cabeçote/mufla de alumínio, 1¼ polegada | 0.082884 | D |
| Unigramas + bigramas | 5 | Cabeçote/mufla de alumínio, 1½ polegada | 0.082884 | D |
| Unigramas + bigramas | 6 | Cabo de bisturi | 0.080078 | D |
| Unigramas + bigramas | 7 | Cureta periodontal Maccall nº 11–12 | 0.079581 | D |
| Unigramas + bigramas | 8 | Scalp nº 27 | 0.075403 | D |
| Unigramas + bigramas | 9 | Abaixador de língua de madeira | 0.072153 | D |
| Unigramas + bigramas | 10 | Tesoura de uso geral, mínimo 15 cm | 0.071408 | D |
| Caracteres | 1 | Lâmina de bisturi nº 15C, inox, caixa com 100 | 0.954419 | S |
| Caracteres | 2 | Lâmina de bisturi nº 24, aço carbono | 0.283114 | S |
| Caracteres | 3 | Dispositivo de infusão venosa, calibre 21 | 0.268389 | D |
| Caracteres | 4 | Dispositivo de infusão venosa, calibre 25 | 0.266586 | D |
| Caracteres | 5 | Dispositivo de infusão venosa, calibre 27 | 0.266354 | D |
| Caracteres | 6 | Dispositivo de infusão venosa, calibre 23 | 0.266283 | D |
| Caracteres | 7 | Dispositivo de infusão venosa, calibre 19 | 0.266269 | D |
| Caracteres | 8 | Tesoura de uso geral, mínimo 15 cm | 0.261851 | D |
| Caracteres | 9 | Seringa descartável 10 ml, bico com rosca | 0.241610 | D |
| Caracteres | 10 | Seringa descartável 10 ml, bico sem rosca | 0.240975 | D |

## Auditoria: café torrado e moído tradicional, pacote de 500 g

Alvo embalado a vácuo, predominantemente arábica, com requisitos de composição e qualidade.

| Método | Posição | Candidato abreviado | Score | Classe |
| --- | ---: | --- | ---: | --- |
| Padrão | 1 | Café, sem especificação | 0.423327 | N |
| Padrão | 2 | Pó de café torrado e moído, 500 g | 0.375288 | S |
| Padrão | 3 | Tira reagente de glicemia | 0.217686 | D |
| Padrão | 4 | Oxímetro de pulso | 0.207714 | D |
| Padrão | 5 | Indicador biológico para autoclave | 0.205349 | D |
| Padrão | 6 | Cloreto de sódio 20%, 10 ml | 0.201327 | D |
| Padrão | 7 | Cadeira fixa | 0.196719 | D |
| Padrão | 8 | Nobreak 2200 VA | 0.194795 | D |
| Padrão | 9 | Cesta básica com múltiplos produtos | 0.190371 | D |
| Padrão | 10 | Material médico tubular estéril, descrição iniciada sem nome | 0.187642 | D |
| Unigramas + bigramas | 1 | Café, sem especificação | 0.283433 | N |
| Unigramas + bigramas | 2 | Pó de café torrado e moído, 500 g | 0.265983 | S |
| Unigramas + bigramas | 3 | Indicador biológico para autoclave | 0.107593 | D |
| Unigramas + bigramas | 4 | Tira reagente de glicemia | 0.103528 | D |
| Unigramas + bigramas | 5 | Material médico tubular estéril, descrição iniciada sem nome | 0.100234 | D |
| Unigramas + bigramas | 6 | Cloreto de sódio 20%, 10 ml | 0.099882 | D |
| Unigramas + bigramas | 7 | Sonda para aspiração nº 08 | 0.098721 | D |
| Unigramas + bigramas | 8 | Sonda para aspiração nº 16 | 0.098685 | D |
| Unigramas + bigramas | 9 | Sonda para aspiração nº 12 | 0.098646 | D |
| Unigramas + bigramas | 10 | Sonda para aspiração nº 06 | 0.098583 | D |
| Caracteres | 1 | Café, sem especificação | 0.359855 | N |
| Caracteres | 2 | Pó de café torrado e moído, 500 g | 0.339102 | S |
| Caracteres | 3 | Copo plástico descartável, 200 ml | 0.228197 | D |
| Caracteres | 4 | Massa para modelar | 0.219957 | D |
| Caracteres | 5 | Tira reagente de glicemia | 0.205201 | D |
| Caracteres | 6 | Lenço facial de papel | 0.203950 | D |
| Caracteres | 7 | Cesta básica com múltiplos produtos | 0.202901 | D |
| Caracteres | 8 | Agulha odontológica descartável | 0.188895 | D |
| Caracteres | 9 | Atadura de crepe, 12 cm | 0.188454 | D |
| Caracteres | 10 | Atadura de crepe, 20 cm | 0.188058 | D |

## Avaliação dos métodos

- **Padrão:** melhor resultado agregado nesta amostra (7/30 semelhantes). Foi o único a recuperar “sabão pasta” no top 10, mas também trouxe muitos produtos diferentes. Eu o manteria como referência inicial, não como decisão automática.
- **Unigramas + bigramas:** menor proporção de semelhantes (5/30). Não recuperou “sabão pasta” nem a lâmina nº 24 no top 10; incluiu shampoo e três cabeçotes de alumínio. Os pares de palavras não resolveram o ruído de frases administrativas.
- **Caracteres:** resultado intermediário (6/30). Colocou as duas lâminas nas posições 1 e 2, porém completou o ranking com produtos diferentes. O score 0.954419 da lâmina nº 15C não elimina a diferença de numeração e especificação.
- **Café:** os três métodos recuperaram o mesmo único semelhante e a mesma descrição incerta nas duas primeiras posições; os oito candidatos restantes são diferentes. Nessa consulta não há vencedor pelas contagens.
- Trechos repetidos sobre embalagem, registro sanitário, laudos e qualidade parecem contribuir para aproximações indevidas. Scores altos não são probabilidades de equivalência; scores entre métodos não possuem calibração comum.
- Um top 10 fixo sempre devolve dez resultados, mesmo sem dez candidatos pertinentes. A amostra é pequena e os rankings se sobrepõem; a ordem observada não justifica declarar um método superior em geral.
- Para comparação de preços, a revisão precisa ser mais estrita: apresentação, peso/volume, unidade comercial, composição, material e numeração devem ser compatíveis. Nenhuma marcação S deste relatório comprova intercambialidade ou comparabilidade de preço.
