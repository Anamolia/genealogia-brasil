"""quem_e.py: as fotos sem nome. As famílias são inventadas."""
import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import arquivos  # noqa: E402
import quem_e  # noqa: E402

JPG = b"\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00" + b"\0" * 20 + b"\xff\xd9"
RESPOSTA = """Respostas de Tia Iara, em 30/12/2026

Foto: fotos/a.jpg
1. Rita Curió [30% da esquerda, 40% do alto]
2. não sei [70% da esquerda, 40% do alto]
Onde e quando: na praça do Ipê, 1950

Foto: ../../fora.jpg
1. Quirino
"""


class QuemE(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.casa = Path(t.name) / "minha-familia"
        (self.casa / "fotos").mkdir(parents=True)
        for n in "abc":
            (self.casa / f"fotos/{n}.jpg").write_bytes(JPG + n.encode())
        (self.casa / "fotos/c.txt").write_text("Quem é: Bento", "utf-8")
        arquivos.gravar(self.casa, [{**dict.fromkeys(arquivos.COLUNAS, ""), "arquivo": f"fotos/{n}.jpg", "pessoas": p} for n, p in (("a", ""), ("b", "Bento Jatobá"))])

    def roda(self, *args):
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            quem_e.main([*args, "--casa", str(self.casa)])
        return s.getvalue()

    def test_so_entra_foto_sem_ninguem(self):
        self.assertIn("1 foto em", self.roda())
        s = (self.casa / "quem-e.html").read_text("utf-8")
        self.assertIn('"fotos/a.jpg"', s)
        self.assertNotRegex(s, r"fotos/[bc]\.jpg")
        self.assertNotRegex(s, r'(?:src|href)="https?:|fetch\(|XMLHttpRequest')

    def test_pasta_de_fora_nao_vale(self):
        with self.assertRaises(SystemExit):
            self.roda("..")

    def test_a_resposta_volta_para_o_lado_da_foto(self):
        r = self.casa.parent / "respostas.txt"
        r.write_text(RESPOSTA, "utf-8")
        s = self.roda("trazer", str(r))
        self.assertIn("Não achei ../../fora.jpg", s)
        texto = (self.casa / "fotos/a.txt").read_text("utf-8")
        self.assertIn("segundo Tia Iara, em 30/12/2026", texto)
        self.assertIn("na praça do Ipê", texto)
        self.assertEqual({x["arquivo"]: x["pessoas"] for x in arquivos.ler(self.casa)}["fotos/a.jpg"], "Rita Curió", '"não sei" não é nome')
        self.assertFalse((self.casa.parent.parent / "fora.txt").exists())

    def test_trazer_duas_vezes_nao_repete_e_outra_pessoa_soma(self):
        r = self.casa.parent / "respostas.txt"
        for texto in (RESPOSTA, RESPOSTA, RESPOSTA.replace("Tia Iara", "Davi")):
            r.write_text(texto, "utf-8")
            self.roda("trazer", str(r))
        self.assertEqual((self.casa / "fotos/a.txt").read_text("utf-8").count("Quem é, segundo"), 2)

    def test_arquivo_sem_resposta(self):
        r = self.casa.parent / "respostas.txt"
        r.write_text("oi, tudo bem?", "utf-8")
        with self.assertRaises(SystemExit):
            self.roda("trazer", str(r))


if __name__ == "__main__":
    unittest.main()
