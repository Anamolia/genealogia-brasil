#!/usr/bin/env python3
"""Acha as lembranças da família dentro da conversa do WhatsApp: quem falou, de quem, e em que dia.

  python3 ferramentas/conversa.py "Conversa do WhatsApp com Tia Rita.zip"
  python3 ferramentas/conversa.py conversa.txt --de "Tia Rita"     só o que ela disse
  python3 ferramentas/conversa.py conversa.zip --sobre "Bento"     só as mensagens que falam dele
  python3 ferramentas/conversa.py conversa.zip --guardar           grava em minha-familia, com as fotos e os áudios citados

Como tirar a conversa: no WhatsApp, abra a conversa ou o grupo e escolha Exportar conversa. No Android fica nos três pontinhos, em Mais. No
iPhone, toque no nome lá em cima e desça até o fim. Mande para você mesmo e baixe no computador.

A tia já contou muita coisa em anos de mensagem, no meio dos bom-dias. O script separa as que falam de quem está na lista de nomes, de
parentesco ("a mãe da vó"), de vida antiga (nasceu, casou, veio de navio, sítio, apelido) e de ano. Mostra também os áudios
e as fotos que vieram logo depois, porque a história costuma estar neles.

É lembrança, e não prova: entra como "memória da família". Conversa tem assunto de gente viva, então leia antes de usar, e peça licença a
quem contou. Nada sai do computador: o script não acessa a internet, e --guardar só escreve em minha-familia/.
"""
import argparse
import datetime
import re
import sys
import zipfile
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import nomes  # noqa: E402

CASA = AQUI.parent / "minha-familia"
MARCAS = dict.fromkeys(map(ord, "\u200e\u200f\u202a\u202b\u202c\u2068\u2069\ufeff"))  # letras invisíveis que o iPhone põe no meio
# Android: "12/03/2024 14:05 - Tia Rita: oi". iPhone: "[12/03/2024, 14:05:33] Tia Rita: oi". O ano pode ter dois números
LINHA = re.compile(r"^\[?(\d{1,2})[/.](\d{1,2})[/.](\d{2,4}),?\s+(?:às\s+)?(\d{1,2}:\d{2})(?::\d{2})?(?:\s*([ap])\.?\s?m\.?)?\]?\s*(?:[-–]\s*)?(.*)$", re.I)
ANEXO = re.compile(r"<(?:anexado|attached):\s*([^>]+)>|^\s*([^\s/\\:]+\.\w{2,5})\s*\((?:arquivo anexado|file attached)\)", re.I)
SEM_ARQUIVO = re.compile(r"<(?:m[íi]dia oculta|arquivo de m[íi]dia oculto|media omitted)>|(?:[áa]udio|imagem|image|audio|v[íi]deo) (?:ocultad[oa]|omitted)", re.I)
TIPO = {".opus": "áudio", ".ogg": "áudio", ".m4a": "áudio", ".mp3": "áudio", ".aac": "áudio", ".jpg": "foto", ".jpeg": "foto", ".png": "foto", ".webp": "figurinha", ".mp4": "vídeo", ".mov": "vídeo", ".pdf": "documento"}
GENTE = r"(?:av[oô]s?|av[óo]s?|v[oó]|v[oô]|vov[oóôò]|voinh[oa]|nonn[oa]|non[oa]|pai|m[ãa]e|ti[oa]s?|bis[ao]?|bisav[óôo]s?|bisa|biso|trisav[óôo]s?|padrinh[oa]|madrinha|sogr[oa]|irm[ãa]o?s?|prim[oa]s?)"
PARENTE = re.compile(rf"\b(?:bisav[óôo]s?|bisa|biso|trisav[óôo]s?|tatarav[óôo]s?|(?:pais?|m[ãa]e|irm[ãa]o?s?|ti[oa]s?|prim[oa]s?)\s+d[aoe](?:\s+(?:meu|minha|seu|sua|noss[oa]))?\s+{GENTE})\b", re.I)
VIDA = re.compile(r"\b(?:nasceu|nascid[oa]|faleceu|morreu|batizad[oa]|batismo|casou|casaram|enterrad[oa]|sepultad[oa]|cemit[ée]rio|vi[úu]v[oa]|imigrante|navio|veio d[aoe]|vieram d[aoe]|chegou d[aoe]|descendente|sobrenome|apelido|chamavam|se chamava|registrad[oa]|cert[ií]d[ãa]o|cart[óo]rio|invent[áa]rio|heran[çc]a|s[íi]tio d[aoe]|fazenda d[aoe]|roça|escravizad[oa]|parteira|criad[oa] por|filh[oa] de|neto de|neta de|primeir[oa] (?:mulher|marido|esposa)|antigamente|naquele tempo)\b", re.I)
ANO = re.compile(r"(?<![\d/.,-])(1[789]\d\d)(?![\d/,-]|\.\d)")


def ler_conversa(caminho):
    """(texto, {nome do anexo: como ler}). Do .zip, só o .txt da conversa é lido; os anexos ficam lá."""
    if caminho.suffix.lower() != ".zip":
        pasta = caminho.parent
        return decodifica(caminho.read_bytes()), {p.name: p.read_bytes for p in pasta.iterdir() if p.is_file() and p != caminho}
    try:
        z = zipfile.ZipFile(caminho)
    except zipfile.BadZipFile:
        sys.exit(f"Não consegui abrir {caminho}. Baixe de novo ou descompacte e passe o .txt.")
    dentro = [i for i in z.infolist() if not i.is_dir()]
    textos = [i for i in dentro if i.filename.lower().endswith(".txt")]
    alvo = max(textos, key=lambda i: (bool(re.search(r"whatsapp|_chat|conversa", i.filename, re.I)), i.file_size), default=None)
    if not alvo:
        sys.exit("Este .zip não tem o texto da conversa. No WhatsApp, use Exportar conversa.")
    if alvo.file_size > 200_000_000:
        sys.exit("O texto da conversa é grande demais para ler.")
    # só o nome do arquivo conta: o caminho escrito dentro do .zip não decide onde nada é gravado
    return decodifica(z.read(alvo)), {re.split(r"[/\\]", i.filename)[-1]: (lambda i=i: z.read(i)) for i in dentro if i is not alvo}


def decodifica(bruto):
    try:
        return bruto.decode("utf-8-sig")
    except UnicodeDecodeError:
        return bruto.decode("cp1252", errors="replace")


def mensagens(texto):
    """[{dia, hora, de, texto, anexo}]. A linha sem data continua a mensagem de cima; aviso do WhatsApp não tem autor e sai."""
    lidas = []
    for linha in texto.translate(MARCAS).replace("\u202f", " ").replace("\xa0", " ").splitlines():
        m = LINHA.match(linha)
        if m:
            lidas.append((m, [m[6]]))
        elif lidas:
            lidas[-1][1].append(linha)
    # celular em inglês escreve o mês antes: se algum "mês" passa de 12, é isso
    mes_antes = any(int(m[2]) > 12 for m, _ in lidas) and not any(int(m[1]) > 12 for m, _ in lidas)
    r = []
    for m, partes in lidas:
        d, mes = (int(m[2]), int(m[1])) if mes_antes else (int(m[1]), int(m[2]))
        ano = int(m[3]) + (2000 if len(m[3]) == 2 else 0)
        try:
            dia = datetime.date(ano, mes, d)
        except ValueError:
            continue
        de, dois, corpo = "\n".join(partes).partition(": ")
        if not dois or "\n" in de or len(de) > 60:
            continue
        a = ANEXO.search(corpo)
        anexo = (a[1] or a[2]).strip() if a else "não veio" if SEM_ARQUIVO.search(corpo) else ""
        corpo = SEM_ARQUIVO.sub("", ANEXO.sub("", corpo)).strip()
        r.append({"dia": dia, "hora": m[4] + (f" {m[5].lower()}m" if m[5] else ""), "de": de.strip(), "texto": corpo, "anexo": anexo})
    return r


def separa(msgs, familia, de=None, sobre=None):
    """Põe em cada mensagem os motivos de ela interessar: quem é citado, parentesco, vida antiga, ano."""
    pessoas = [nomes.Pessoa(x) for x in familia if x["tipo"] != "não é"]
    achados, soltos = nomes.procurar([(n, m["texto"]) for n, m in enumerate(msgs) if m["texto"]], pessoas) if pessoas else ({}, {})
    citados = {}
    for p in pessoas:
        for a in achados[id(p)]:
            if a["forca"] > 1:
                citados.setdefault(a["pagina"], []).append(p.nome)
    for sobrenome, casos in soltos.items():
        for lista in casos.values():
            for n, escrito, _ in lista:
                citados.setdefault(n, []).append(f"{escrito} (fora da lista)")
    escolhidas = []
    quer = nomes.limpo(sobre) if sobre else ""
    for n, m in enumerate(msgs):
        if de and nomes.limpo(de) not in nomes.limpo(m["de"]):
            continue
        texto, motivos = m["texto"], []
        if n in citados:
            motivos.append(", ".join(dict.fromkeys(citados[n])))
        if PARENTE.search(texto):
            motivos.append("parentesco")
        if VIDA.search(texto):
            motivos.append("vida antiga")
        if ANO.search(texto):
            motivos.append("ano")
        if quer:
            if not re.search(rf"\b{re.escape(quer)}", nomes.limpo(texto)):
                continue
            motivos = motivos or ["fala de quem você pediu"]
        # "casou" ou "2 da tarde" sozinhos são conversa de hoje: vale nome, parentesco, ou duas pistas juntas
        elif not (n in citados or "parentesco" in motivos or len(motivos) > 1):
            continue
        escolhidas.append((n, motivos))
    return escolhidas


def anexos_perto(msgs, n, minutos=6):
    """O que veio junto ou logo depois, da mesma pessoa: até seis mensagens adiante, no mesmo dia."""
    r = [msgs[n]["anexo"]] if msgs[n]["anexo"] else []
    for m in msgs[n + 1:n + 1 + minutos]:
        if m["dia"] != msgs[n]["dia"] or m["de"] != msgs[n]["de"]:
            break
        if m["anexo"]:
            r.append(m["anexo"])
    return r


def tipo_do(anexo):
    return TIPO.get(Path(anexo).suffix.lower(), "arquivo")


def escreve(msgs, escolhidas):
    linhas, dia = [], None
    for n, motivos in escolhidas:
        m = msgs[n]
        if m["dia"] != dia:
            dia = m["dia"]
            linhas += ["", f"{dia:%d/%m/%Y}"]
        linhas.append(f"  {m['de']}, {m['hora']}: {re.sub(chr(10) + '+', ' / ', m['texto'])}")
        linhas.append(f"      ({'; '.join(motivos)})")
        for a in anexos_perto(msgs, n):
            linhas.append("      logo depois veio um áudio, foto ou vídeo que não está no arquivo: exporte com mídia" if a == "não veio" else f"      {tipo_do(a)}: {a}")
    return linhas


def guarda(casa, origem, msgs, escolhidas, anexos):
    """O texto vai para audios/, onde ficam as conversas. O que veio anexado vai para entrada/, para ser lido e receber nome."""
    base = re.sub(r"[^a-z0-9]+", "-", nomes.limpo(re.sub(r"^(?:Conversa do WhatsApp com|WhatsApp Chat (?:with|-))\s*", "", origem.stem, flags=re.I))).strip("-") or "conversa"
    destino = casa / "audios" / f"{msgs[escolhidas[-1][0]]['dia'].year}_conversa_{base}.txt"
    if destino.exists():
        sys.exit(f"Já existe {destino}. Não mexi em nada: mude o nome dele ou apague, e rode de novo.")
    copiados, entrada = [], casa / "entrada"
    for n, _ in escolhidas:
        for a in anexos_perto(msgs, n):
            nome = re.split(r"[/\\]", a)[-1]
            if nome in anexos and nome not in copiados and Path(nome).suffix.lower() in TIPO and TIPO[Path(nome).suffix.lower()] != "figurinha":
                entrada.mkdir(parents=True, exist_ok=True)
                dados, novo, k = anexos[nome](), entrada / nome, 2
                while novo.exists() and novo.read_bytes() != dados:  # outra foto com o mesmo nome: as duas ficam
                    novo, k = entrada / f"{Path(nome).stem}_{k}{Path(nome).suffix}", k + 1
                if not novo.exists():
                    novo.write_bytes(dados)
                copiados.append(nome)
    destino.parent.mkdir(parents=True, exist_ok=True)
    destino.write_text(f"Lembranças tiradas da conversa {origem.name}, em {datetime.date.today():%d/%m/%Y}. É memória da família, e não prova.\n" + "\n".join(escreve(msgs, escolhidas)) + "\n", "utf-8")
    print(f"Guardei {len(escolhidas)} {'mensagem' if len(escolhidas) == 1 else 'mensagens'} em {destino}")
    if copiados:
        print(f"{len(copiados)} {'anexo' if len(copiados) == 1 else 'anexos'} em {entrada}: ouça e escreva o que dizem, um .txt com o mesmo nome ao lado.")


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("arquivo", type=Path, help="o .zip ou o .txt que o WhatsApp exportou")
    ap.add_argument("--de", help="só as mensagens de uma pessoa")
    ap.add_argument("--sobre", help="só as mensagens que têm esta palavra")
    ap.add_argument("--guardar", action="store_true", help="grava em minha-familia/audios, e os anexos em minha-familia/entrada")
    ap.add_argument("--max", type=int, default=40, help="quantas mensagens mostrar (o normal é 40; com --guardar vão todas)")
    ap.add_argument("--casa", type=Path, default=CASA, help="a pasta da família (padrão: minha-familia)")
    o = ap.parse_args(argv)
    if not o.arquivo.is_file():
        sys.exit(f"Não achei {o.arquivo}")
    texto, anexos = ler_conversa(o.arquivo)
    msgs = mensagens(texto)
    if not msgs:
        sys.exit("Não reconheci as mensagens. O arquivo precisa ser o que sai de Exportar conversa, no WhatsApp.")
    familia = nomes.ler(o.casa / "nomes.csv")
    escolhidas = separa(msgs, familia, o.de, o.sobre)
    print(f"{len(msgs)} mensagens, de {msgs[0]['dia']:%d/%m/%Y} a {msgs[-1]['dia']:%d/%m/%Y}. {len(escolhidas)} {'parece' if len(escolhidas) == 1 else 'parecem'} lembrança da família.")
    if not familia:
        print("Ainda não há lista de nomes: procurei só pelas palavras de parentesco e de vida antiga. Com a lista, acho também pelos nomes.")
    if not escolhidas:
        return
    if o.guardar:
        guarda(o.casa, o.arquivo, msgs, escolhidas, anexos)
        return
    print("\n".join(escreve(msgs, escolhidas[:o.max])))
    if len(escolhidas) > o.max:
        print(f"\nE mais {len(escolhidas) - o.max}. Use --max, --de, --sobre ou --guardar.")
    print("\nÉ lembrança, e não prova. Pergunte mais a quem contou, e procure o papel.")


if __name__ == "__main__":
    from saida import acentos
    acentos()
    main()
