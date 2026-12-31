"""conversa.py: lembranças no WhatsApp. A conversa é inventada."""
import contextlib
import io
import datetime
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import conversa  # noqa: E402

CONVERSA = """12/03/2024 14:00 - As mensagens são protegidas com a criptografia de ponta a ponta.
12/03/2024 14:05 - Tia Iara: bom dia, já casou o sono com o café?
12/03/2024 14:06 - Tia Iara: A mãe da vó se chamava Rita Curió
veio do Ipê em 1902
12/03/2024 14:07 - Tia Iara: PTT-0001.opus (arquivo anexado)
12/03/2024 14:09 - Davi: que legal
13/03/2024 09:00 - Davi: chego às 2 da tarde
"""


class Conversa(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.pasta = Path(t.name)
        self.casa = self.pasta / "minha-familia"
        self.casa.mkdir()
        self.zip = self.pasta / "Conversa do WhatsApp com Tia Iara.zip"
        with zipfile.ZipFile(self.zip, "w") as z:
            z.writestr("Conversa do WhatsApp com Tia Iara.txt", CONVERSA)
            z.writestr("PTT-0001.opus", b"som")
            z.writestr("../../fora.opus", b"nao")

    def roda(self, *args):
        s = io.StringIO()
        with contextlib.redirect_stdout(s):
            conversa.main([str(self.zip), "--casa", str(self.casa), *args])
        return s.getvalue()

    def test_separa_a_lembranca_do_bom_dia(self):
        s = self.roda()
        self.assertIn("Rita Curió / veio do Ipê em 1902", s)
        self.assertIn("áudio: PTT-0001.opus", s)
        self.assertNotRegex(s, "bom dia|2 da tarde|que legal")
        self.assertIn("1 parece lembrança", s)

    def test_acha_pelo_nome_da_lista(self):
        familia = [{**dict.fromkeys(conversa.nomes.COLUNAS, ""), "nome": "Bento Jatobá", "nasceu": "1880", "morreu": "1950"}]
        msgs = conversa.mensagens("12/03/2024 14:05 - Iara: o Bento Jatobá gostava de rede")
        self.assertEqual(conversa.separa(msgs, familia), [(0, ["Bento Jatobá"])])

    def test_filtros(self):
        self.assertIn("0 parecem", self.roda("--de", "Davi"))
        self.assertIn("2 da tarde", self.roda("--sobre", "chego"))

    def test_iphone_e_celular_em_ingles(self):
        m = conversa.mensagens("\u200e[3/14/24, 2:05:33\u202fPM] Iara: oi\n[3/15/24, 2:06:00 PM] Iara: \u200e<attached: 0001-PHOTO.jpg>")
        self.assertEqual([x["dia"] for x in m], [datetime.date(2024, 3, 14), datetime.date(2024, 3, 15)])
        self.assertEqual(m[1]["anexo"], "0001-PHOTO.jpg")

    def test_guardar_so_escreve_na_pasta_da_familia(self):
        self.roda("--guardar")
        self.assertEqual(sorted(p.relative_to(self.pasta).as_posix() for p in self.pasta.rglob("*") if p.is_file()),
                         ["Conversa do WhatsApp com Tia Iara.zip", "minha-familia/audios/2024_conversa_tia-iara.txt", "minha-familia/entrada/PTT-0001.opus"])
        self.assertIn("memória da família", (self.casa / "audios/2024_conversa_tia-iara.txt").read_text("utf-8"))
        with self.assertRaises(SystemExit):
            self.roda("--guardar")

    def test_anexo_de_mesmo_nome_nao_apaga_o_que_ja_estava(self):
        (self.casa / "entrada").mkdir()
        (self.casa / "entrada/PTT-0001.opus").write_bytes(b"outro som")
        self.roda("--guardar")
        self.assertEqual((self.casa / "entrada/PTT-0001.opus").read_bytes(), b"outro som")
        self.assertEqual((self.casa / "entrada/PTT-0001_2.opus").read_bytes(), b"som")

    def test_arquivo_que_nao_e_conversa(self):
        ruim = self.pasta / "outro.txt"
        ruim.write_text("lista de compras", "utf-8")
        self.zip = ruim
        with self.assertRaises(SystemExit):
            self.roda()


if __name__ == "__main__":
    unittest.main()
