# Como contribuir

Toda ajuda vale: guia de um estado, fonte que você testou, erro num texto, método novo, script.

## A regra de ouro
**Nenhum dado de família.** Nem da sua, nem de outra, nem de gente que morreu há 200 anos. Sem nome, código de ficha, link de registro, foto de documento, matrícula de certidão. Exemplo é sempre inventado, e tem que parecer inventado: por aqui usamos árvores e passarinhos (Bento Jatobá, Rita Curió).

Isso vale também para issue, comentário e imagem. O que entra no GitHub fica no histórico.

## O que mais falta
1. **Guia do seu estado.** Copie [fontes/MODELO-ESTADO.md](fontes/MODELO-ESTADO.md). Pode ser curto. Dois arquivos testados valem mais que vinte links copiados.
2. **Povos indígenas**, em [metodos/10-escravidao.md](metodos/10-escravidao.md) ou num guia próprio.
3. **Imigrantes** da Espanha, Alemanha, Japão, Líbano, Síria, Polônia e Ucrânia.
4. **Índices de outros arquivos** no formato de `ferramentas/indice_apeb.py`.

## Como mandar

Sem saber git:
1. Abra uma [issue](https://github.com/jotage0410/genealogia-brasil/issues/new/choose) e conte. Já ajuda.
2. Ou abra o arquivo aqui no site, clique no lápis e proponha a mudança. O GitHub cria a cópia e o pull request.

Com git:
1. Faça um fork e um ramo.
2. Mude uma coisa por pull request.
3. Rode a conferência e os testes:

```bash
python3 ferramentas/confere.py
```

```bash
python3 -m unittest discover -s testes -p "teste_*.py"
```

4. Abra o pull request e preencha a lista.

Usando o Claude: "li o CONTRIBUTING, quero mandar o que está em `minha-familia/PARA-O-REPOSITORIO.md`". Leia o texto antes de mandar.

## Como é aprovado
Ninguém escreve direto na `main`. Cada pull request passa pela conferência automática e precisa da aprovação de quem mantém o projeto. Pode demorar uns dias.

O que ajuda a aprovar:
- **Diga o que testou e quando.** "Procurei um nome que sei que está lá e voltou" vale ouro.
- **Marque o que só leu.** "Está na página oficial, não testei" é ótimo.
- Fato com fonte. Lei e regra com link e data.
- Texto em português simples, curto, para quem nunca usou um arquivo.

O que não entra:
- jeito de furar bloqueio, código de verificação ou limite de site;
- raspagem ou download em massa;
- pesquisa de gente viva;
- propaganda de serviço pago.

## Licença
Ao contribuir, você concorda que o texto e o código fiquem sob a licença [MIT](LICENSE).
