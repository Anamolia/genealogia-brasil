# Ferramentas

Python 3.9 ou mais novo, sem instalar nada. No Windows, troque `python3` por `py`. O Claude roda sozinho quando precisa.

| Script | Para quê |
|---|---|
| `grafias.py` | Lista as grafias antigas de um sobrenome, buscas com curinga e a expressão para achar todas |
| `pdf_texto.py` | Tira o texto de um PDF, página por página. Com `--ocr`, lê PDF que é foto |
| `buscar_texto.py` | Procura todos os sobrenomes da árvore em livros já em texto |
| `indice_apeb.py` | Junta em uma linha cada processo do índice de inventários da Bahia. Base para outros arquivos |
| `matricula.py` | Lê os 32 números da certidão e diz livro, folha e termo |
| `processo.py` | Monta o número novo de um processo antigo |
| [`arvore/`](arvore/README.md) | Monta a página da árvore em HTML |
| `confere.py` | Procura dado pessoal e link quebrado antes de publicar aqui |

## Um livro em PDF, do começo ao fim

```bash
python3 ferramentas/pdf_texto.py minha-familia/livros/livro.pdf minha-familia/livros/livro.txt
```

```bash
python3 ferramentas/buscar_texto.py minha-familia/livros/livro.txt --lista minha-familia/sobrenomes.txt --grafias
```

`sobrenomes.txt` tem um nome por linha. Ponha todos os da árvore, não só os do ramo que levou ao livro.

O `--ocr` usa o leitor do próprio Mac (precisa das ferramentas de desenvolvedor da Apple). Com `--rapido` sai em segundos, mas erra mais. Em outros sistemas, instale o [OCRmyPDF](https://ocrmypdf.readthedocs.io) com o idioma português.

Achou? Abra a imagem da página. A leitura automática troca letra e data.
