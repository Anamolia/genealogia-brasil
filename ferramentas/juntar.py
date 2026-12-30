#!/usr/bin/env python3
"""Junta a pesquisa do primo com a sua: os nomes, as buscas já feitas e os papéis que ele tem e você não.

  python3 ferramentas/juntar.py "C:/Downloads/pasta-do-primo"          mostra o que entraria, sem mexer em nada
  python3 ferramentas/juntar.py minha-familia_2026-12-29.zip           também lê a cópia feita pelo copia.py
  python3 ferramentas/juntar.py pasta-do-primo --de "Davi" --fazer     junta, e anota que veio do Davi

Duas pessoas pesquisando a mesma família leem o mesmo livro duas vezes. Com o diário dele junto do seu, o buscas.py avisa que
a folha já foi lida. O papel que ele achou entra no seu índice, e o seu nomes.csv ganha as grafias que ele conhece.

O que entra: linhas novas de nomes.csv, buscas.csv e arquivos.csv, e os arquivos das pastas de papéis. O seu nunca é trocado:
campo vazio é preenchido, e onde os dois discordam fica o seu, com o aviso. Papel igual não entra duas vezes, mesmo com outro nome.
Dossiê, propostas e árvore ficam de fora: para comparar as árvores, use comparar.py. Quem pode estar vivo não entra na lista.

Sem --fazer, nada muda. Com ele, as três tabelas de antes ficam guardadas em minha-familia/antes-de-juntar-DIA/. Não acessa a internet.
"""
import argparse
import datetime
import hashlib
import shutil
import sys
import tempfile
import zipfile
from pathlib import Path, PurePosixPath

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import arquivos  # noqa: E402
import buscas  # noqa: E402
import nomes  # noqa: E402
import tabela_csv  # noqa: E402

CASA = AQUI.parent / "minha-familia"
TABELAS = ("nomes.csv", "buscas.csv", "arquivos.csv")
PAPEIS = arquivos.IMAGEM | arquivos.AUDIO | {".pdf", ".txt", ".md", ".mp4", ".mov"}


class Fonte:
    """A pasta do primo, solta ou dentro de um .zip. Só entram caminhos simples: nada de "..", nem de arquivo de fora dela."""

    def __init__(self, caminho):
        self.zip = None
        if caminho.is_dir():
            todos = {p.relative_to(caminho).as_posix(): p for p in caminho.rglob("*") if p.is_file() and not p.is_symlink()}
        else:
            try:
                self.zip = zipfile.ZipFile(caminho)
            except (zipfile.BadZipFile, OSError):
                sys.exit(f"Não consegui abrir {caminho}. Precisa ser a pasta minha-familia do primo, ou um .zip dela.")
            todos = {i.filename.replace("\\", "/"): i for i in self.zip.infolist() if not i.is_dir()}
        todos = {k: v for k, v in todos.items() if not k.startswith("/") and ":" not in k and ".." not in PurePosixPath(k).parts}
        raizes = [str(PurePosixPath(k).parent) for k in todos if PurePosixPath(k).name in TABELAS]
        if not raizes:
            sys.exit(f"Não achei nomes.csv, buscas.csv nem arquivos.csv em {caminho}. É a pasta minha-familia do primo?")
        raiz = min(raizes, key=len)
        antes = "" if raiz == "." else raiz + "/"
        self.tem = {k[len(antes):]: v for k, v in todos.items() if k.startswith(antes)}

    def bytes(self, nome):
        v = self.tem[nome]
        return self.zip.read(v) if self.zip else v.read_bytes()

    def tamanho(self, nome):
        v = self.tem[nome]
        return v.file_size if self.zip else v.stat().st_size

    def tabela(self, nome, colunas, obrigatorias, chave):
        if nome not in self.tem:
            return []
        with tempfile.TemporaryDirectory() as t:
            p = Path(t) / nome
            p.write_bytes(self.bytes(nome))
            return tabela_csv.ler(p, colunas, obrigatorias, chave)


def junta_nomes(meus, dele, de):
    """(lista nova, entraram, completados, discordam, vivos)"""
    entraram, completados, discordam, vivos = [], [], [], 0
    for x in dele:
        x = {**dict.fromkeys(nomes.COLUNAS, ""), **{k: v for k, v in x.items() if k in nomes.COLUNAS}}
        if nomes.pode_estar_viva(x["nasceu"], x["morreu"]):
            vivos += 1
            continue
        if de:
            x["onde"] = f"{x['onde']}, de {de}" if x["onde"] else f"de {de}"
        igual = next((m for m in meus if nomes.mesma({**m, "onde": ""}, {**x, "onde": ""})), None)
        if igual:
            for c, rotulo in (("morreu", "morte"), ("conjuge", "cônjuge"), ("sexo", "sexo")):
                if igual[c] and x[c] and nomes.limpo(igual[c]) != nomes.limpo(x[c]):
                    discordam.append(f"{igual['nome']}, {rotulo}: o seu diz {igual[c].replace('|', ', ')}, o dele diz {x[c].replace('|', ', ')}")
            if nomes.completar(igual, {**x, "onde": ""}):
                completados.append(igual["nome"])
            continue
        xara = next((m for m in meus if nomes.limpo(m["nome"]) == nomes.limpo(x["nome"])), None)
        if xara:
            discordam.append(f"{x['nome']}: o seu tem {resumo(xara)}, o dele tem {resumo(x)}. Entrou em outra linha: são duas pessoas, ou alguém errou")
        meus.append(x)
        entraram.append(x["nome"])
    return meus, entraram, completados, discordam, vivos


def resumo(x):
    return ", ".join(f"{r} {x[c].replace('|', ' e ')}" for c, r in (("nasceu", "nascimento"), ("pais", "pais")) if x[c]) or "só o nome"


def junta_buscas(minhas, dele, de):
    chave = lambda x: tuple(nomes.limpo(x.get(c, "")) for c in buscas.COLUNAS if c != "quem")
    tenho, novas = {chave(x) for x in minhas}, []
    for x in dele:
        if chave(x) not in tenho:
            tenho.add(chave(x))
            novas.append({**x, "quem": x.get("quem") or de or ""})
    return minhas + novas, novas


def papeis(casa, fonte):
    """(copiar: {nome dele: nome aqui}, iguais: {nome dele: nome aqui}). Foto e texto com o mesmo nome andam juntos."""
    por_tamanho = {}
    for p in arquivos.todos(casa, arquivos.GUARDADAS + ("entrada",)):
        por_tamanho.setdefault(p.stat().st_size, []).append(p)
    marcas, copiar, iguais = {}, {}, {}

    def meu_igual(nome):
        candidatos = por_tamanho.get(fonte.tamanho(nome), [])
        if not candidatos:
            return None
        marca = hashlib.sha256(fonte.bytes(nome)).hexdigest()
        for p in candidatos:
            if marcas.setdefault(p, None) is None:
                marcas[p] = arquivos.impressao(p)
            if marcas[p] == marca:
                return p.relative_to(casa).as_posix()
        return None

    grupos = {}
    for nome in sorted(fonte.tem):
        p = PurePosixPath(nome)
        if p.parts[0] in arquivos.GUARDADAS and len(p.parts) > 1 and p.suffix.lower() in PAPEIS and not p.name.startswith("."):
            grupos.setdefault(str(p.with_suffix("")), []).append(nome)
    ocupados = set()
    for base, irmaos in grupos.items():
        achados = {n: meu_igual(n) for n in irmaos}
        iguais.update({n: a for n, a in achados.items() if a})
        faltam = [n for n in irmaos if not achados[n]]
        if not faltam:
            continue
        # a foto já está aqui e só a transcrição é nova: ela vai para o lado da foto, se o lugar está vago
        par = next((a for a in achados.values() if a), None)
        alvo = str(PurePosixPath(par).with_suffix("")) if par else base
        vago = lambda a: not any((casa / f"{a}{PurePosixPath(n).suffix}").exists() for n in faltam) and a not in ocupados
        if not (vago(alvo) if par else vago(alvo) and not list((casa / alvo).parent.glob(f"{PurePosixPath(alvo).name}.*"))):
            n = 2
            while list((casa / base).parent.glob(f"{PurePosixPath(base).name}_{n}.*")) or f"{base}_{n}" in ocupados:
                n += 1
            alvo = f"{base}_{n}"
        ocupados.add(alvo)
        copiar.update({n: alvo + PurePosixPath(n).suffix for n in faltam})
    return copiar, iguais


def junta_indice(meu, dele, copiar, iguais, de):
    tenho, novas = {x["arquivo"] for x in meu}, []
    for x in dele:
        aqui = copiar.get(x["arquivo"])
        if x["arquivo"] in iguais:
            m = next((y for y in meu if y["arquivo"] == iguais[x["arquivo"]]), None)
            if m:  # o mesmo papel: soma quem ele reconheceu ali, e completa o que está em branco
                mais = [p for p in nomes.partes(x["pessoas"]) if nomes.limpo(p) not in {nomes.limpo(q) for q in nomes.partes(m["pessoas"])}]
                m["pessoas"] = "|".join(nomes.partes(m["pessoas"]) + mais)
                for c in ("ano", "tipo", "lugar", "resumo", "link"):
                    m[c] = m[c] or x[c]
                continue
            aqui = iguais[x["arquivo"]]
        if aqui and aqui not in tenho:
            tenho.add(aqui)
            novas.append({**x, "arquivo": aqui, "nome_original": x["nome_original"] or x["arquivo"], "guardado_em": datetime.date.today().isoformat(), "resumo": (x["resumo"] + (f" (veio de {de})" if de else "")).strip()})
    return meu + novas, novas


def mostra(titulo, l, maximo):
    if l:
        print(f"\n{titulo}: {len(l)}")
        for x in l[:maximo]:
            print(f"  {x}")
        if len(l) > maximo:
            print(f"  e mais {len(l) - maximo} (use --max)")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonte", type=Path, help="a pasta minha-familia da outra pessoa, ou um .zip dela")
    ap.add_argument("--de", help="de quem veio, para ficar anotado")
    ap.add_argument("--fazer", action="store_true", help="junta de verdade. Sem isto, só mostra")
    ap.add_argument("--max", type=int, default=15, help="quantas linhas de cada lista mostrar")
    ap.add_argument("--casa", type=Path, default=CASA, help="a sua pasta (padrão: minha-familia)")
    o = ap.parse_args(argv)
    casa = o.casa.resolve()
    if not o.fonte.exists():
        sys.exit(f"Não achei {o.fonte}")
    if not casa.is_dir():
        sys.exit(f"Não achei {casa}. Crie minha-familia/ primeiro (roteiro comecar).")
    if o.fonte.resolve() == casa:
        sys.exit("Esta já é a sua pasta. Diga a pasta da outra pessoa.")
    fonte = Fonte(o.fonte)
    regra = {"nomes.csv": (nomes.COLUNAS, ("nome",), "nome"), "buscas.csv": (buscas.COLUNAS, ("dia", "onde"), "onde"), "arquivos.csv": (arquivos.COLUNAS, ("arquivo",), "arquivo")}
    with tabela_csv.trava(casa / "nomes.csv"), tabela_csv.trava(casa / "buscas.csv"), tabela_csv.trava(casa / "arquivos.csv"):
        meu = {t: tabela_csv.ler(casa / t, *regra[t]) for t in TABELAS}
        dele = {t: fonte.tabela(t, *regra[t]) for t in TABELAS}
        lista, entraram, completados, discordam, vivos = junta_nomes(meu["nomes.csv"], dele["nomes.csv"], o.de)
        diario, novas = junta_buscas(meu["buscas.csv"], dele["buscas.csv"], o.de)
        copiar, iguais = papeis(casa, fonte)
        indice, no_indice = junta_indice(meu["arquivos.csv"], dele["arquivos.csv"], copiar, iguais, o.de)
        verbo = "ENTRARAM" if o.fazer else "ENTRARIAM"
        mostra(f"NOMES QUE {verbo}", entraram, o.max)
        mostra("NOMES QUE VOCÊ JÁ TINHA, COM ALGO A MAIS", completados, o.max)
        mostra(f"BUSCAS QUE {verbo}", [", ".join(x for x in (b["dia"], b["onde"], b["procurei"], b["anos"], b["resultado"]) if x) for b in novas], o.max)
        mostra(f"PAPÉIS QUE {verbo}", [k if k == v else f"{v}  (lá era {k})" for k, v in copiar.items()], o.max)
        mostra("OS DOIS DISCORDAM. Ficou o seu, confira no papel", discordam, o.max)
        if iguais:
            print(f"\n{len(iguais)} {'papel já estava' if len(iguais) == 1 else 'papéis já estavam'} aqui.")
        if vivos:
            print(f"{vivos} {'nome ficou' if vivos == 1 else 'nomes ficaram'} de fora: sem óbito e com menos de 110 anos.")
        if not (entraram or completados or novas or copiar):
            print("Nada novo: você já tem tudo o que ele tem.")
            return
        if not o.fazer:
            print("\nNada mudou. Para juntar de verdade, rode de novo com --fazer.")
            return
        volta, n = casa / f"antes-de-juntar-{datetime.date.today().isoformat()}", 2
        while volta.exists():
            volta, n = casa / f"antes-de-juntar-{datetime.date.today().isoformat()}-{n}", n + 1
        volta.mkdir()
        for t in TABELAS:
            if (casa / t).exists():
                shutil.copy2(casa / t, volta / t)
        for k, v in copiar.items():
            (casa / v).parent.mkdir(parents=True, exist_ok=True)
            with open(casa / v, "xb") as f:  # "x": se o arquivo existir, para em vez de escrever por cima
                f.write(fonte.bytes(k))
        for t, linhas in (("nomes.csv", lista), ("buscas.csv", diario), ("arquivos.csv", indice)):
            if linhas:
                tabela_csv.gravar(casa / t, linhas, regra[t][0])
    print(f"\nPronto. As tabelas de antes estão em {volta}.")
    print("Agora passe os nomes novos pelos seus papéis: python3 ferramentas/nomes.py texto minha-familia")


if __name__ == "__main__":
    from saida import acentos
    acentos()
    main()
