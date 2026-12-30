"""mudancas.py: por onde a família passou. As famílias são inventadas."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import mudancas  # noqa: E402

HOJE = 2026


def gente(pos, nome, nasc=None, morte=None, **mais):
    def bloco(x):
        texto, lugar = x if isinstance(x, tuple) else (x, None)
        return {"texto": str(texto), "ano": int(str(texto)[-4:]), "lugar": lugar} if texto else None
    return {"pos": pos, "nome": nome, "nivel": "provado", "nasc": bloco(nasc), "morte": bloco(morte), **mais}


VIVOS = [gente(1, "Zelda Ximbica", vivo=True), gente(2, "Zeno Ximbica", 1960, vivo=True), gente(3, "Zilá Ximbica", 1962, vivo=True)]


class Base(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.pasta = Path(t.name)

    def grava(self, *pessoas, **familia):
        lugares = [{"slug": "ipe", "nome": "Vila do Ipê", "regiao": "Bahia"}, {"slug": "cedro", "nome": "Cedro", "regiao": "Minas Gerais"}, {"slug": "porto", "nome": "Porto", "regiao": "Portugal"}]
        for nome, dados in (("pessoas", {"pessoas": [*VIVOS, *pessoas]}), ("documentos", {"documentos": []}), ("lugares", {"lugares": lugares}), ("familia", familia)):
            (self.pasta / f"{nome}.json").write_text(json.dumps(dados, ensure_ascii=False), "utf-8")

    def roda(self, *args):
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            mudancas.main([*args, "--dados", str(self.pasta)], HOJE)
        self.assertNotRegex(s.getvalue(), "Zelda|Zeno|Zilá|Ximbica")
        return s.getvalue()


class Mudancas(Base):
    def test_o_nascimento_do_filho_aperta_a_mudanca(self):
        self.grava(gente(4, "Bento Jatobá", (1885, "cedro"), 1950), gente(9, "Rita Curió", (1860, "ipe"), (1920, "cedro")))
        s = self.roda("--pessoa", "Rita Curió")
        self.assertIn("mudou entre 1860 e 1885", s)
        self.assertIn("nasceu Bento Jatobá", s)

    def test_a_chegada_ao_brasil(self):
        self.grava(gente(4, "Bento Jatobá", (1885, "ipe"), 1950), gente(8, "Simão Jatobá", (1855, "porto"), (1910, "ipe")))
        s = self.roda()
        self.assertRegex(s, "(?s)Simão Jatobá.*1855.*(1885|1910)")
        self.assertRegex(s.lower(), "chegaram ao brasil: 1")

    def test_quem_nunca_mudou_nao_entra(self):
        self.grava(gente(4, "Bento Jatobá", (1885, "ipe"), (1950, "ipe")))
        self.assertNotIn("Bento", self.roda())


if __name__ == "__main__":
    unittest.main()
