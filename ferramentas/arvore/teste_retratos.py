"""Testes do campo "retrato" do monta.py. Rode: python3 ferramentas/arvore/teste_retratos.py"""
import base64, json, pathlib, sys, tempfile, unittest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
sys.dont_write_bytecode = True
import monta as m  # noqa: E402

JPG = base64.b64decode('/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAgGBgcGBQgHBwcJCQgKDBQNDAsLDBkSEw8UHRofHh0aHBwgJC4nICIsIxwcKDcpLDAxNDQ0Hyc5PTgyPC4zNDL/wAALCAABAAEBAREA/8QAFAABAAAAAAAAAAAAAAAAAAAACf/EABQQAQAAAAAAAAAAAAAAAAAAAAD/2gAIAQEAAD8AKp//2Q==')


class Retratos(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.p = pathlib.Path(self.t.name)
        (self.p / 'dados').mkdir()
        (self.p / 'fotos').mkdir()
        for n in ('casal.jpg', 'retrato-bento.jpg', 'grupo-com-clara.jpg'):
            (self.p / 'fotos' / n).write_bytes(JPG + n.encode())

    def tearDown(self):
        self.t.cleanup()

    def faz(self, pai=None, eu=None, papeis=None, sem_vivos=False, com_vivos=False, mais=(), foto='casal.jpg'):
        pessoas = [{'pos': 1, 'nome': 'Clara Sabiá', 'sexo': 'F', 'vivo': True, **(eu or {})},
                   {'pos': 2, 'nome': 'Bento Sabiá', 'sexo': 'M', 'morte': {'texto': '1950', 'ano': 1950}, 'nivel': 'provado', **(pai or {})}, *mais]
        docs = [{'slug': 'casal', 'titulo': 'Retrato do casal', 'tipo': 'foto', 'foto': foto, 'papeis': papeis or [{'pos': 2, 'papel': 'na foto'}]}]
        (self.p / 'dados' / 'pessoas.json').write_text(json.dumps({'pessoas': pessoas}), 'utf-8')
        (self.p / 'dados' / 'documentos.json').write_text(json.dumps({'documentos': docs}), 'utf-8')
        h, avisos, _ = m.monta(self.p / 'dados', self.p / 'fotos', sem_vivos, hoje=2026, com_vivos=com_vivos)
        d = h.split('id="dados">', 1)[1].split('</script>', 1)[0]
        d = json.loads(d)
        d['retratos'] = {k: x['retrato'] for k, x in m.casas_com_retrato(d['pessoas']) if 'retrato' in x}
        return d, avisos

    def test_recorte_de_documento_nao_repete_a_foto(self):
        d, _ = self.faz({'retrato': {'foto': 'casal.jpg', 'corte': [.1, .1, .4], 'por': 'A legenda diz.'}})
        self.assertEqual(d['retratos'], {'2': {'foto': 'casal.jpg', 'corte': [.1, .1, .4], 'por': 'A legenda diz.'}})
        self.assertEqual(list(d['fotos']), ['casal.jpg'])

    def test_foto_propria_entra(self):
        d, _ = self.faz({'retrato': 'retrato-bento.jpg'})
        self.assertEqual(d['retratos']['2'], {'foto': 'retrato-bento.jpg'})
        self.assertIn('retrato-bento.jpg', d['fotos'])

    def test_corte_em_foto_que_nao_esta_na_pagina_nao_leva_o_grupo_junto(self):
        d, avisos = self.faz({'retrato': {'foto': 'grupo-com-clara.jpg', 'corte': [0, 0, .5]}})
        self.assertEqual(d['retratos'], {})
        self.assertNotIn('grupo-com-clara.jpg', d['fotos'])
        self.assertTrue(any('recorte antes' in a for a in avisos))

    def test_pessoa_viva_fica_sem_retrato(self):
        irmao = {'nome': 'Davi Sabiá', 'sexo': 'M', 'vivo': True, 'retrato': 'retrato-bento.jpg'}
        for com_vivos in (False, True):
            with self.subTest(com_vivos=com_vivos):
                d, avisos = self.faz(eu={'retrato': 'retrato-bento.jpg', 'irmaos': [irmao]}, com_vivos=com_vivos)
                self.assertEqual(d['retratos'], {})
                self.assertNotIn('retrato', json.dumps(d['pessoas']))
                self.assertNotIn('retrato-bento.jpg', d['fotos'])
                self.assertEqual(sum('o retrato não entrou' in a for a in avisos), 2)

    def test_irmao_e_outro_casamento(self):
        x = {'anos': '1890 a 1940', 'retrato': 'retrato-bento.jpg'}
        d, _ = self.faz({'irmaos': [{'nome': 'Rui Sabiá', 'anos': '1888 a 1930'}, {'nome': 'Alípio Sabiá', **x}], 'pares': [{'nome': 'Joana Imbuia', **x}]})
        self.assertEqual(sorted(d['retratos']), ['2:1', '2:p0'])

    def test_mesma_pessoa_em_dois_lugares(self):
        rui = {'nome': 'Rui Curió', 'anos': '1880 a 1930', 'nivel': 'provado'}
        mais = [{'pos': 3, 'nome': 'Ana Curió', 'anos': '1910 a 1960', 'nivel': 'provado'}, {'pos': 4, **rui}, {'pos': 6, **rui, 'mesmo_que': 4, 'retrato': 'retrato-bento.jpg'}]
        d, _ = self.faz(mais=mais)
        self.assertEqual(sorted(d['retratos']), ['4', '6'])

    def test_mesma_pessoa_em_tres_lugares(self):
        rui = {'nome': 'Rui Curió', 'anos': '1880 a 1930', 'nivel': 'provado'}
        for dona in (4, 6, 14):
            with self.subTest(dona=dona):
                mais = [{'pos': 3, 'nome': 'Ana Curió', 'anos': '1910 a 1960', 'nivel': 'provado'}, {'pos': 7, 'nome': 'Eva Curió', 'anos': '1890 a 1960', 'nivel': 'provado'},
                        *({'pos': q, **rui, **({'mesmo_que': 4} if q != 4 else {}), **({'retrato': 'retrato-bento.jpg'} if q == dona else {})} for q in (4, 6, 14))]
                d, _ = self.faz(mais=mais)
                self.assertEqual(sorted(d['retratos']), ['14', '4', '6'])

    def test_mesma_pessoa_com_a_ficha_da_foto_fora_da_arvore(self):
        rui = {'nome': 'Rui Curió', 'anos': '1880 a 1930', 'nivel': 'provado'}
        (self.p / 'dados' / 'familia.json').write_text(json.dumps({'fora': [4]}), 'utf-8')
        mais = [{'pos': 3, 'nome': 'Ana Curió', 'anos': '1910 a 1960', 'nivel': 'provado'}, {'pos': 7, 'nome': 'Eva Curió', 'anos': '1890 a 1960', 'nivel': 'provado'},
                {'pos': 4, **rui, 'retrato': 'retrato-bento.jpg'}, {'pos': 6, **rui, 'mesmo_que': 4}, {'pos': 14, **rui, 'mesmo_que': 4}]
        d, _ = self.faz(mais=mais)
        self.assertEqual((sorted(d['retratos']), 4 in [p['pos'] for p in d['pessoas']]), (['14', '6'], False))

    def test_sobrinho_nao_deixa_rastro(self):
        d, avisos = self.faz({'irmaos': [{'nome': 'Rui Sabiá', 'anos': '1888 a 1930', 'filhos': [{'nome': 'Ivo Sabiá', 'anos': '1910 a 1960', 'retrato': 'retrato-bento.jpg'}]}]})
        self.assertNotIn('retrato-bento', json.dumps(d))
        self.assertTrue(any('Ivo' in a for a in avisos))

    def test_o_que_nao_vale_e_avisado(self):
        for r in ({'foto': 'nao-existe.jpg'}, {'foto': 'casal.jpg', 'corte': [.8, 0, .4]}, {'foto': 'casal.jpg', 'corte': 'meio'}, {'foto': 'casal.jpg', 'corte': [0, 0, 0]}, 7, {}):
            with self.subTest(r=r):
                d, avisos = self.faz({'retrato': r})
                self.assertEqual(d['retratos'], {})
                self.assertTrue(not r or any('o retrato não entrou' in a for a in avisos))

    def test_sem_vivos_troca_o_nome_do_arquivo_e_o_texto(self):
        d, _ = self.faz({'retrato': {'foto': 'retrato-bento.jpg', 'por': 'Clara Sabiá disse quem é.'}}, sem_vivos=True)
        self.assertEqual(d['retratos']['2']['foto'], 'retrato-1')
        self.assertIn('retrato-1', d['fotos'])
        self.assertNotIn('Clara', json.dumps(d, ensure_ascii=False))

    def test_sem_vivos_avisa_quando_a_legenda_tem_primeiro_nome_de_viva_e_de_falecida(self):
        outra = [{'pos': 3, 'nome': 'Clara Curió', 'sexo': 'F', 'anos': '1910 a 1960', 'nivel': 'provado'}]
        for por, avisa in (('Clara reconheceu quem é.', True), ('A legenda diz quem é.', False)):
            with self.subTest(por=por):
                _, avisos = self.faz({'retrato': {'foto': 'retrato-bento.jpg', 'por': por}}, mais=outra, sem_vivos=True)
                self.assertEqual(any('confira quem é' in a for a in avisos), avisa)

    def test_sem_vivos_a_foto_que_mostra_gente_viva_leva_o_recorte_junto(self):
        d, _ = self.faz({'retrato': {'foto': 'casal.jpg', 'corte': [0, 0, .5]}}, papeis=[{'pos': 2, 'papel': 'na foto'}, {'pos': 1, 'papel': 'na foto'}], sem_vivos=True)
        self.assertEqual((d['retratos'], d['fotos']), ({}, {}))

    def test_a_mesma_foto_escrita_de_outro_jeito_continua_presa_ao_documento(self):
        (self.p / 'fotos' / 'copia.jpg').write_bytes((self.p / 'fotos' / 'casal.jpg').read_bytes())
        com_viva = [{'pos': 2, 'papel': 'na foto'}, {'pos': 1, 'papel': 'na foto'}]
        for doc, ret in (('./casal.jpg', 'casal.jpg'), ('casal.jpg', './casal.jpg'), ('fotos/casal.jpg', 'casal.jpg'), ('casal.jpg', 'copia.jpg')):
            with self.subTest(doc=doc, ret=ret):
                d, _ = self.faz({'retrato': ret}, papeis=com_viva, sem_vivos=True, foto=doc)
                self.assertEqual((d['retratos'], d['fotos']), ({}, {}))
                d, _ = self.faz({'retrato': {'foto': ret, 'corte': [0, 0, .5]}}, foto=doc)
                self.assertEqual((d['retratos']['2']['foto'], list(d['fotos'])), (doc, [doc]))


if __name__ == '__main__':
    unittest.main()
