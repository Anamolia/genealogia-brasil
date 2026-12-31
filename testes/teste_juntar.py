"""juntar.py: a pesquisa do primo com a sua. As famílias são inventadas."""
import contextlib
import io
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import arquivos  # noqa: E402
import buscas  # noqa: E402
import juntar  # noqa: E402
import nomes  # noqa: E402
import tabela_csv  # noqa: E402


class Juntar(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.raiz = Path(t.name)
        self.meu, self.dele = self.raiz / "meu", self.raiz / "dele"
        self.pasta(self.meu, [dict(nome="Bento Jatobá", nasceu="1850", morreu="", pais="Simão Jatobá|Rita Curió")], {"evidencias/1880_x.jpg": b"minha foto", "evidencias/igual.jpg": b"o mesmo papel"})
        self.pasta(self.dele, [dict(nome="Bento Jatobá", nasceu="1850", morreu="1910", pais="Simão Jatobá|Rita Curió", formas="Bento Jatubá"),
                               dict(nome="Luzia Umbu", nasceu="1860", morreu="1930"), dict(nome="Zelda Ximbica", nasceu="1990")],
                   {"evidencias/1880_x.jpg": b"outra foto", "evidencias/1880_x.txt": b"transcricao", "evidencias/outro-nome.jpg": b"o mesmo papel"},
                   [dict(dia="2026-01-02", onde="Livro 3 do Ipê", procurei="Jatobá", resultado="nada")])

    def pasta(self, p, gente, papeis, diario=()):
        for nome, dados in papeis.items():
            (p / nome).parent.mkdir(parents=True, exist_ok=True)
            (p / nome).write_bytes(dados)
        for nome, linhas, m in (("nomes.csv", gente, nomes), ("buscas.csv", diario, buscas), ("arquivos.csv", [dict(arquivo=n) for n in papeis if n.endswith(".jpg")], arquivos)):
            if linhas:
                tabela_csv.gravar(p / nome, [{**dict.fromkeys(m.COLUNAS, ""), **x} for x in linhas], m.COLUNAS)

    def retrato(self):
        return {q.relative_to(self.meu).as_posix(): q.read_bytes() for q in self.meu.rglob("*") if q.is_file() and q.suffix != ".lock"}

    def roda(self, *args, fonte=None):
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            juntar.main([str(fonte or self.dele), "--casa", str(self.meu), *args])
        self.assertNotIn("Zelda", s.getvalue())
        return s.getvalue()

    def test_sem_fazer_nada_muda(self):
        antes = self.retrato()
        s = self.roda()
        self.assertIn("Luzia Umbu", s)
        self.assertIn("Livro 3 do Ipê", s)
        self.assertIn("Nada mudou", s)
        self.assertEqual(self.retrato(), antes)

    def test_fazer_soma_e_guarda_o_de_antes(self):
        antes = self.retrato()
        self.roda("--fazer", "--de", "Davi")
        agora = self.retrato()
        lista = {x["nome"]: x for x in nomes.ler(self.meu / "nomes.csv")}
        self.assertEqual(sorted(lista), ["Bento Jatobá", "Luzia Umbu"])
        self.assertEqual(lista["Bento Jatobá"]["morreu"], "1910")
        self.assertIn("Davi", lista["Luzia Umbu"]["onde"])
        self.assertEqual(agora["evidencias/1880_x.jpg"], b"minha foto", "o meu papel nunca é trocado")
        self.assertEqual((agora["evidencias/1880_x_2.jpg"], agora["evidencias/1880_x_2.txt"]), (b"outra foto", b"transcricao"), "foto e texto andam juntos")
        self.assertNotIn("evidencias/outro-nome.jpg", agora, "papel igual com outro nome não entra de novo")
        volta = next(k for k in agora if k.startswith("antes-de-juntar-") and k.endswith("/nomes.csv"))
        self.assertEqual(agora[volta], antes["nomes.csv"])

    def test_segunda_vez_nao_traz_nada(self):
        self.roda("--fazer")
        self.assertIn("Nada novo", self.roda("--fazer"))

    def test_onde_discordam_fica_o_meu(self):
        self.pasta(self.meu, [dict(nome="Bento Jatobá", nasceu="1850", morreu="1905", pais="Simão Jatobá|Rita Curió")], {})
        self.assertRegex(self.roda("--fazer"), "o seu diz 1905, o dele diz 1910")
        self.assertEqual(next(x for x in nomes.ler(self.meu / "nomes.csv") if x["nome"] == "Bento Jatobá")["morreu"], "1905")

    def test_zip_com_caminho_de_fora(self):
        z = self.raiz / "primo.zip"
        with zipfile.ZipFile(z, "w") as f:
            for p in self.dele.rglob("*"):
                if p.is_file():
                    f.write(p, "minha-familia/" + p.relative_to(self.dele).as_posix())
            f.writestr("minha-familia/evidencias/../../../fora.jpg", b"nao")
        self.roda("--fazer", fonte=z)
        self.assertTrue((self.meu / "evidencias/1880_x_2.jpg").exists())
        self.assertFalse(list(self.raiz.parent.glob("fora.jpg")) or list(self.raiz.rglob("fora.jpg")))

    def test_a_propria_pasta_e_pasta_errada(self):
        for ruim in (self.meu, self.raiz / "nada", self.meu / "evidencias"):
            with self.subTest(ruim.name), self.assertRaises(SystemExit):
                self.roda(fonte=ruim)


if __name__ == "__main__":
    unittest.main()
