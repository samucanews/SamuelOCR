"""Dados fictícios. A apresentação não deve apagar a evidência do OCR."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import Mock

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import forms
import inteligente
import leitura
import leituras_imoveis as views
import nomenclatura
import review

HEADER='## Página 1\nRegistro de Imóveis\nMatrícula: 22.333 Ficha 01\n'
BAD=('IMÓVEL: Apartamento  18, com área privativa principal de 50,00m?, área privativa  07,\n'
     'acessória de 5,00m½, área privativa total de 55,00m2, Palmeiras, com direito à garagem.\n')
GOOD=('IMÓVEL: Apartamento 07, situado na Rua das Palmeiras, 18, com área privativa principal '
      'de 50,00m?, área privativa acessória de 5,00m?, área privativa total de 55,00m?, '
      'com direito à garagem.\n')
REF=('AV-1-22.333\nMatrícula 22.333, referente ao imóvel situado na Rua das Palmeiras, '
     'n.º 18 / Apto. 07, nesta cidade de Vila Azul/MG.\n')
PROSE=' '.join('Relatório de dados do registro com conteúdo suficiente em cada uma das páginas para conferir. '
               +chr(97+j//26)+chr(97+j%26)+'\n' for j in range(81))


class Leituras(unittest.TestCase):
    def test_recover_same_page_only(self):
        for alt,ok in [(HEADER.split('\n',1)[1]+GOOD,True),
                       (GOOD,False),('Matrícula 22.334\n'+GOOD,False),
                       ('Matrícula 22.333\n'+GOOD.replace('50,00','51,00'),False),
                       ('Matrícula 22.333\n'+GOOD.replace('Palmeiras','Acácias'),False)]:
            raw=HEADER+BAD+REF+forms.fold(alt,'Leitura alternativa (Tesseract)')
            md=review.render('a.pdf',raw,[])
            head,_,audit=md.partition('## Transcrição bruta')
            self.assertIn(raw.strip(),audit)
            self.assertEqual('descrição reorganizada com Tesseract' in head,ok)
            self.assertEqual('Apartamento 07, situado' in head,ok)
            self.assertEqual('descrição reorganizada' in inteligente.compact_source(md),ok)

    def test_keep_other_page(self):
        main=HEADER+BAD+REF+'\n## Página 2\n'
        raw=main+forms.fold('Matrícula 22.333\n'+GOOD,'Tesseract')
        self.assertEqual(views.recover(main,raw),(main,''))

    def test_embedded_text(self):
        self.assertTrue(leitura.dense_text(PROSE))
        for bad in [PROSE[:600],PROSE+'CPF: 000',PROSE+' �',PROSE+'~'*90,
                    PROSE.replace('\n',' '),PROSE+'52m²',PROSE+'IPTU: 00']:
            self.assertFalse(leitura.dense_text(bad))
        page=Mock()
        page.get_size.return_value=(600,800)
        page.get_textpage.return_value.get_text_bounded.side_effect=['a'*300]*3+['']
        self.assertFalse(leitura.covered(page))
        page.get_textpage.side_effect=ValueError()
        self.assertFalse(leitura.covered(page))

    def test_condense_audit(self):
        raw=HEADER+GOOD+PROSE+'\n### Leitura da imagem\n'+GOOD+PROSE+'Código 7777'
        md=review.render('a.pdf',raw,[])
        head,_,audit=md.partition('## Transcrição bruta')
        self.assertIn('repetição abreviada',head)
        self.assertEqual(head.count('Apartamento 07, situado'),1)
        self.assertIn('Código 7777',audit)
        self.assertEqual(audit.count('Apartamento 07, situado'),2)
        other=PROSE+'\n### Leitura da imagem\n'+'Outros dados 123. '*90
        self.assertEqual(views.condense(other),(other,''))

    def test_same_property_different_files(self):
        with tempfile.TemporaryDirectory() as tmp:
            d=Path(tmp)
            paths=[d/f'{i}.pdf' for i in range(4)]
            for i,p in enumerate(paths):
                p.write_bytes(bytes([i if i<3 else 0]))
            def convert(p):
                text=HEADER+GOOD+PROSE
                if p==paths[1]:
                    text+=' Informações extras.'
                if p==paths[2]:
                    text=text.replace('Palmeiras','Acácias')
                return review.render(p,text,[])
            r,e=inteligente.run(paths,convert)
            self.assertFalse(e)
            report=r.read_text(encoding='utf8')
            self.assertIn('Arquivos 01, 02 — possível versão',report)
            self.assertIn('Trecho sugerido',report)
            self.assertIn('04 idêntico ao arquivo 01',report)
            self.assertEqual(report.count('## Conteúdo do arquivo'),3)
            self.assertNotIn('01, 02, 03 — possível',report)

    def test_conflicting_office_or_code(self):
        for a,b in [('1º RI','2º RI'),('','')]:
            x=('11','rua teste, 12','apto 23')
            data={1:(x,a,{'1':PROSE},set() if a else {'111'}),
                  2:(x,b,{'1':PROSE},set() if b else {'222'})}
            self.assertFalse(views.compare(data,set()))

    def test_iptu_portal(self):
        raw=('IPTU (Exercício de 2021)\nDados do Imóvel:\nInscrição: 01.0023.0004-001  N° Data de Cadastro:\n'
             'CPF/CNPJ: ***  Endereço RUA TESTE, 000022 - Centro CEP\n'
             'do Imóvel 00.000-000\nIPTU - 2021')
        md=review.render('a.png',raw,[])
        self.assertIn('Endereço do imóvel: RUA TESTE, 000022',md)
        k,x=nomenclatura.classify(md)
        self.assertEqual(nomenclatura.describe(k,x,'detalhado'),'IPTU 01.0023.0004-001 - 2021 - RUA TESTE, 000022')
        self.assertEqual(nomenclatura.describe(k,x,'discreto'),'IPTU')
        self.assertFalse(views.iptu_rows(raw.replace('Dados do Imóvel','Dados do titular')))
        self.assertFalse(views.iptu_rows(raw+'\nInscrição: 33.4455'))
        self.assertNotIn('RUA TESTE',str(views.iptu_rows(raw.replace('do Imóvel 00','do titular 00'))))
