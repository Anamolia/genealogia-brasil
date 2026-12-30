"""partilha.py: quantos herdeiros havia. Os valores são inventados."""
import contextlib
import io
import sys
import unittest
from pathlib import Path

CASA = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CASA / "ferramentas"))
import partilha  # noqa: E402


def roda(*args, **mais):
    s = io.StringIO()
    with contextlib.redirect_stdout(s):
        partilha.main([str(a) for a in args], **mais)
    return s.getvalue()


class Partilha(unittest.TestCase):
    def test_metade_da_viuva_e_o_resto_por_igual(self):
        s = roda("--monte", "4:800$000", "--parte", "300$000", "--filhos", 7)
        self.assertIn("Eram 8 herdeiros", s)
        self.assertIn("falta 1", s)

    def test_divida_sai_antes_e_sem_viuva_nao_ha_metade(self):
        self.assertIn("Eram 8 herdeiros", roda("--monte", "5:000$000", "--parte", "300$000", "--dividas", "200$000"))
        self.assertIn("Eram perto de 16 herdeiros", roda("--monte", "4:800$000", "--parte", "300$000", "--sem-meacao"))

    def test_o_pedaco_do_testamento_muda_em_1907(self):
        self.assertIn("Eram 4 herdeiros", roda("--monte", "2:400$000", "--parte", "200$000", "--terca", "--ano", 1862))
        self.assertIn("Eram 3 herdeiros", roda("--monte", "2:400$000", "--parte", "200$000", "--terca", "--ano", 1912))

    def test_conta_que_nao_fecha(self):
        self.assertIn("A conta não fecha", roda("--monte", "4:800$000", "--parte", "1:700$000"))

    def test_metade_da_parte_e_neto(self):
        s = roda("--partes", "300$000", "300$000", "150$000", "150$000")
        self.assertIn("são netos", s)
        self.assertRegex(s, "já tinham morrido: 3")

    def test_sem_os_numeros(self):
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            roda("--monte", "4:800$000")


if __name__ == "__main__":
    unittest.main()
