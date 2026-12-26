---
name: times
description: Põe vários agentes para pesquisar ao mesmo tempo, um por ramo ou por tipo de fonte, com regras comuns, e junta tudo no fim. Use em "manda vários times", "pesquisa tudo de uma vez", "mega time", "faz em paralelo".
argument-hint: "[ramos ou assuntos; vazio = todos os pontos fracos do dossiê]"
---

# Times

Pedido: $ARGUMENTS

Muitos pesquisam, um só escreve na árvore. Quem coordena é você.

## 1. Monte os times

Leia o dossiê e divida com fronteira clara, para ninguém pesquisar a mesma pessoa. Divisões que funcionam:

- um por ramo (sobrenome e cidade);
- um para fontes fora do FamilySearch: índices de arquivo, escrituras, livros;
- um para jornais, se há gente com cargo, loja ou farda;
- um para fichas repetidas na árvore coletiva;
- para um antepassado com patente ou cargo, dois times: um nos livros de igreja, outro em patente, almanaque, inventário e jornal.

Diga à pessoa quantos times vai lançar e avise, uma vez, que time grande gasta mais do plano dela. Ela já pediu? Lance.

## 2. Dê a cada um este pedido

Lance todos de uma vez, com a ferramenta de agentes. Complete o que está entre chaves.

```
Você é o time {RAMO}. Trabalhe em {PASTA DO REPOSITÓRIO}.
Leia primeiro: CLAUDE.md, minha-familia/DOSSIE.md, metodos/14-times.md,
metodos/01-caminhos.md, metodos/02-prova.md e fontes/{ESTADO}.md.

OBJETIVO: provar ou derrubar estes passos, do mais novo para o mais antigo:
{lista de passos filho -> pai/mãe}
SUSPEITAS: {datas estranhas, homônimos, uniões feitas por outros}
MODO NO FAMILYSEARCH: {navegador ou links}
NÃO É SEU: {ramos dos outros times} e {quem a família deixou de fora}

Só leitura em qualquer site. Sem teto de páginas: pare quando a fila acabar
ou o site avisar. Uma aba só sua; feche no fim.
Escreva apenas em minha-familia/propostas/{ARQUIVO}.md e em minha-familia/evidencias/,
a cada achado. Diga que linhas de 01-caminhos.md fez, quais falharam
e quais não se aplicam. No fim, uma seção "Dicas" sem nome de ninguém.
```

## 3. Enquanto eles trabalham

Não refaça o que delegou. Responda à pessoa, prepare as perguntas para as tias e a lista de portas que só ela abre.

## 4. Quando voltarem

1. **Confira, não acredite.** Abra a imagem de cada registro que muda a árvore. Use `/conferir`. Anote em `minha-familia/CONFERIDOS.md`.
2. Dois times discordam? Resolva na fonte, não por voto.
3. Passe todos os nomes novos pelas notas dos outros times. O padrinho de um pode ser o tio do outro.
4. Reaproveite o mesmo time na rodada seguinte: ele já sabe o que tentou.
5. Junte em quatro listas: **provado**, **provável**, **desligar**, **não entra**. É assim que a pessoa aprova.
6. Mande as "Dicas" que servem para todos para `minha-familia/PARA-O-REPOSITORIO.md`.
