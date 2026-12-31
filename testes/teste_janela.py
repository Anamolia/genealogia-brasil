"""janela.py: em que anos procurar o nascimento e a morte. As famílias são inventadas."""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import janela  # noqa: E402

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
            janela.main([*args, "--dados", str(self.pasta)], HOJE)
        self.assertNotRegex(s.getvalue(), "Zelda|Zeno|Zilá|Ximbica")
        return s.getvalue()


class Janela(Base):
    def test_os_filhos_e_a_morte_fecham_o_periodo(self):
        self.grava(gente(4, "Bento Jatobá", 1880, 1950), gente(8, "Simão Jatobá", None, 1901), gente(9, "Rita Curió", None, 1920))
        s = self.roda("--pessoa", "Rita Curió")
        self.assertRegex(s, r"Rita Curió nasceu entre 1828 e 1868")
        self.assertIn("não antes de 1828", s)
        self.assertIn("não depois de 1868", s)
        self.assertIn("e não uma data", s)

    def test_a_lista_vem_do_mais_curto_ao_mais_longo(self):
        self.grava(gente(4, "Bento Jatobá", 1880, 1950), gente(5, "Olívia Imbuia", 1885, 1960), gente(9, "Rita Curió", None, 1920), gente(10, "Gaspar Imbuia"))
        s = self.roda()
        self.assertLess(s.index("Rita Curió"), s.index("Gaspar Imbuia"))
        self.assertNotIn("Bento Jatobá nasceu", s, "quem já tem a data certa não entra")

    def test_pistas_que_nao_cabem_juntas_viram_aviso(self):
        self.grava(gente(4, "Bento Jatobá", 1880, 1950), gente(9, "Rita Curió", None, 1870))
        s = self.roda("--pessoa", "Rita Curió")
        self.assertRegex(s, "não cabem|não combinam|não fecha")

    def test_nome_que_nao_existe(self):
        self.grava(gente(4, "Bento Jatobá", 1880, 1950))
        with self.assertRaises(SystemExit):
            self.roda("--pessoa", "Quirino")


if __name__ == "__main__":
    unittest.main()
