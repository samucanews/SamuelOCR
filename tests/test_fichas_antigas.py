"""Fichas fictícias. Nunca usar nomes de arquivos como evidência."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import leituras_imoveis
import nomenclatura as names
import review


def alternative(body):
    return '\n<details><summary>Leitura alternativa (Tesseract)</summary>\n'+body+'\n</details>\n'


def title(text,level='detalhado'):
    return names.describe(*names.classify(text),level)


HEADER='## Página 1\nRegistro de Imóveis\nMatrícula 02.456 Livro 2\n'
LOT=('## Página 1\nRegistro de Imóveis\nMATRÍCULA LIVRO N° 2 REGISTRO ANTERIOR\n'
     'R.2-955, Lº\n02456 REGISTRO GERAL\nDATA CURITIBA - PARANÁ\n'
     'IMÓVEL constituído pelo lote 007, do quarteirão 008, do Bairro Sol nesta Capital, com área\n'
     'AV.1-02456 (ORIGEM)\ndo quarteirão 008 do Bairro Sul, originou-se de outra área.\n')
GRID=('## Página 1\nRegistro de Imóveis\nMATRÍCULA IMÓVEL Registro anterior\n'
      'Bairro Novo - 33.333\nBAIRRO ÍNDICE\n09 11 F. 2\n02.456 LOTE QUADRA SEÇÃO\n'
      'Sabia - casa - N.. 22\nProprietário domiciliado na Rua Outra, 15\n'
      'CARACTERÍSTICAS\nCasa residencial, à rua Tabia, 22, com área construída de 82m2.\n'
      'R.2-02456\nMatrícula 02.456 Livro 2\nAV-3-02,.456. Protocolo 12345\n')
STREET='CARACTERÍSTICAS\nCasa residencial, à rua Sabiá, 22, com área.'


class FichasAntigas(unittest.TestCase):
    def test_prior_in_column(self):
        raw=LOT+alternative(LOT.replace('Sol','Sul'))
        self.assertEqual(title(raw),'Matrícula 02.456 - Lote 007 - Quadra 008 - Sul - Curitiba PR')
        self.assertEqual(title(raw,'discreto'),'Matrícula')
        self.assertNotIn('Sol',title(LOT))
        self.assertNotIn('Sul',title(LOT+alternative(LOT.replace('Sol','Sul').replace('007','099'))))

    def test_real_conflict(self):
        self.assertEqual(title(LOT+'R-3-05555\n'),'Matrícula')
        self.assertEqual(title(LOT.replace('AV.1-02456','AV.1-99999')),'Matrícula')
        self.assertEqual(title(LOT.replace('REGISTRO ANTERIOR','OUTRO REGISTRO')),'Matrícula')

    def test_broken_act(self):
        for sep in (',.','..','.,'):
            raw=GRID.replace(',.',sep)
            self.assertEqual(title(raw,'descritivo'),'Matrícula 02.456')
        self.assertEqual(title(GRID.replace('02,.456','02,.777')),'Matrícula')
        self.assertEqual(title(GRID.replace('R.2-02456','')),'Matrícula')
        self.assertEqual(title(GRID+'AV-4-02.222\n'),'Matrícula')

    def test_grid(self):
        self.assertEqual(title(GRID+alternative(STREET)),'Matrícula 02.456 - Rua Sabiá, 22 - Bairro Novo')
        for alt in (STREET.replace('22','25'),STREET.replace('Sabiá','Outra'),'Rua Sabia, 22'):
            self.assertEqual(title(GRID+alternative(alt)),'Matrícula 02.456')
        self.assertEqual(title(GRID+'## Página 2\n'+alternative(STREET)),'Matrícula 02.456')

    def test_area_both_outputs(self):
        raw=HEADER+'Área do lote 280,00m2\n'+alternative(
            'Área construída de 40m² e seu terreno, lote 01. do quarteirão 09 do Bairro Sol, com área de 290,00m2')
        md=review.render('teste.pdf',raw,[])
        self.assertIn(raw,md.split('## Transcrição bruta')[1])
        for result in (md,inteligente.compact_source(md)):
            self.assertIn('Página 1 — Divergência de área (lote) — principal 280,00 m² / Tesseract 290,00 m²',result)

    def test_no_false_area(self):
        raw=HEADER+'Área do lote 1.200,00m2'
        for alt in ('Área construída 80m²','Área do lote 1200,0 m²','Área privativa principal 12m2'):
            self.assertFalse(leituras_imoveis.area_alerts(raw+alternative(alt)))
        self.assertFalse(leituras_imoveis.area_alerts(raw+'\n## Página 2\n'+alternative('Área do lote 88m2')))
        self.assertTrue(leituras_imoveis.area_alerts(HEADER+'Área construída 40m²'+alternative('Área construída 50m²')))

    def test_duplicate_alternatives_and_page(self):
        alt=alternative('Área do terreno 101,00m2')
        raw=HEADER+'## Página 2\nÁrea do lote 102,00m²'+alt+alt
        notes=leituras_imoveis.area_alerts(raw)
        self.assertEqual(len(notes),1)
        self.assertIn('Página 2',notes[0])
        self.assertEqual(notes[0].count('101,00'),1)

    def test_no_repair_without_independent_reference(self):
        raw=GRID.replace('Matrícula 02.456 Livro 2','')
        self.assertFalse(names.classify(raw)[1])
        self.assertTrue(names.warning('Matrícula','detalhado',title(raw)))
        other=GRID.replace('02.456 LOTE','03.456 LOTE')+alternative(STREET)
        self.assertNotIn('Rua',title(other))

    def test_multiple_unrelated_units(self):
        raw=HEADER+'Área privativa principal 100m². Área privativa principal 120m².'
        self.assertFalse(leituras_imoveis.area_alerts(raw+alternative('Área privativa principal 120m²')))
