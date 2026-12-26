---
name: pesquisar-ramo
description: Sobe um ramo da família geração por geração, com todos os métodos da lista, até a fila acabar. Use em "pesquisa o lado da minha avó", "quem eram os pais de fulano", "esse ramo travou", "sobe essa linha".
argument-hint: "[pessoa ou sobrenome, cidade e época]"
---

# Pesquisar um ramo

Alvo: $ARGUMENTS

## Antes

1. Leia `minha-familia/DOSSIE.md` e a proposta do ramo, se existir em `minha-familia/propostas/`.
2. Leia `metodos/01-caminhos.md` (o roteiro) e `metodos/02-prova.md`.
3. Leia `fontes/nacional.md` e o arquivo do estado em `fontes/`. Não tem o estado? Use `/fontes-novas` para montar.
4. Crie `minha-familia/propostas/NOME-DO-RAMO.md` a partir de `modelos/PROPOSTA.md`.

## Ordem que rende

1. **Já existe?** Procure na árvore coletiva se outro parente montou esse pedaço (`/ja-existe`).
2. **O livro existe?** Veja no catálogo e em Imagens que livros daquela cidade há, e de que ano a que ano. Anote os buracos.
3. **Do mais novo para o mais velho.** Certidão e registro civil primeiro. Nascimento civil traz os quatro avós.
4. **A pessoa**: batismo, casamento, óbito, na igreja e no cartório.
5. **Os outros**: irmãos, filhos, padrinhos, testemunhas. Quando a pessoa trava, quem destrava é o irmão.
6. **Fora da igreja**: inventário, escritura, jornal, diário oficial, relatório, patente.
7. **Cidades vizinhas**, com a mesma lista de nomes.

Passe por todas as linhas de `metodos/01-caminhos.md` e marque na proposta: feito, falhou ou não se aplica.

## Como buscar sem se enganar

- Faça a lista de grafias com `python3 ferramentas/grafias.py SOBRENOME` e use curinga (`?` uma letra, `*` várias).
- Busque pelos pais, sem o nome do filho.
- Antes de aceitar zero, busque algo que você sabe que existe naquele livro. Se também der zero, a busca não valeu.
- Erro do site não é "não achei". Anote separado e tente depois.
- Abra a imagem de tudo o que sustenta uma conclusão.

## A cada achado

Grave na proposta: passo (filho para pai), nível, link, palavras exatas, papel de cada pessoa, como foi lido, o que pesa contra. Salve o recorte em `minha-familia/evidencias/`.

Achou alguém interessante, com cargo, viagem, briga ou carta? Anote para `/historia`.

## Quando parar

Quando a lista de caminhos acabou, ou só sobraram portas que a pessoa abre. Não pare por número de páginas.

## No fim

Conte, nesta ordem: o melhor achado e a história dele, o que ficou provado, o que é provável, o que derrubou, e o que falta com o nome do papel que resolve. Termine com a lista pronta para `/lancar`, se houver.
