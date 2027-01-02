"""Controles fictícios de baixa confiança e de orientação, sem OCR externo."""
import json
import runpy
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import inteligente
import ocr_reading
import orientacao
import review


class SummaryTests(unittest.TestCase):
    def document(self, numbers):
        prefix = 'Página 1 · imagem 1 — Vision L'
        alerts = [prefix+str(n)+' · baixa confiança em «amostra»' for n in numbers]
        return review.render('foto.png','## Página 1\nBilhete de teste',alerts)

    def test_many_and_duplicates(self):
        data = self.document([3,1,3,2,*range(7,90)])
        self.assertEqual(inteligente.low_confidence(data,'Arquivo 01'),[
            '- Arquivo 01 · Página 1 · imagem 1 · Vision — L1–L3, L7–L89'])

    def test_ignore_raw_text(self):
        fake = '- Página 1 · imagem 1 — Vision L1 · baixa confiança em «teste»'
        self.assertFalse(inteligente.low_confidence(review.render('a',fake,[]),'A'))
        self.assertFalse(inteligente.low_confidence(self.document([]),'A'))

    def test_zip_and_segments(self):
        notes = [f'Página original 2 · documento 1 · direita · imagem 2 — {m} L3 · baixa confiança em «texto»'
                 for m in ('Tesseract','RapidOCR')]
        part = review.render('a','Teste',notes)
        data = '# teste.zip\n\nItens com texto — 2 de 2\n\n'
        data += '## Item ZIP 001 · a\n\n'+part+'\n## Item ZIP 002 · b\n\n'+self.document([1])
        rows = inteligente.low_confidence(data+'\n---\n\n'+review.FOOTER,'A')
        self.assertEqual(len(rows),3)
        self.assertIn('item ZIP 001 · Página original 2 · documento 1 · direita · imagem 2 · Tesseract',rows[0])
        self.assertIn('RapidOCR',rows[1])
        self.assertIn('item ZIP 002',rows[2])

    def test_report_single_batch_and_copy(self):
        with tempfile.TemporaryDirectory() as tmp:
            files = [Path(tmp)/n for n in ('foto.md','copia.md','limpo.md')]
            for p in files:
                p.write_text(self.document([] if p == files[-1] else [1,2]),encoding='utf8')
            for group in (files[:1], files, files[-1:]):
                report, failed = inteligente.run(group)
                self.assertFalse(failed)
                text = report.read_text(encoding='utf8')
                self.assertIn('divergências — 0 · Outras pendências — 0',text)
                self.assertEqual(text.count('Vision — L1–L2'), int(group[0]==files[0]))
                self.assertEqual('Linhas de OCR com baixa confiança' in text, group[0]==files[0])
                if group == files:
                    self.assertNotIn('«amostra»', text)


class OrientationTests(unittest.TestCase):
    def setUp(self):
        self.rows = [dict(x=.08,y=.1+i*.1,span=.54,h=.03,text=f'Linha de controle {i}',confidence=.95)
                     for i in range(8)]
        self.im = Image.new('L',(600,800),255)

    @patch('orientacao.probe',side_effect=AssertionError('Sondagem desnecessária'))
    def test_four_angles_without_rescanning(self, probe):
        for rotation in (0,90,180,270):
            rows = orientacao.rotate_regions(self.rows,rotation)
            angle = orientacao.choose(self.im,rows,None)
            self.assertEqual(angle,(-rotation)%360)
            fixed = orientacao.rotate_regions(rows,angle)
            for row, expected in zip(fixed,self.rows):
                for key in ('x','y','span','h'):
                    self.assertAlmostEqual(row[key], expected[key])
            self.assertEqual(orientacao.vision_angle(fixed,self.im.size),0)

    def test_overlap_after_rotation(self):
        blocks = [dict(self.rows[0],x=x,y=y,w=.3,h=.08,text=text)
                  for x,y,text in [(.25,.10,'primeira'),(.22,.13,'segunda'),(.7,.13,'coluna')]]
        result = ocr_reading.from_regions('Vision',blocks,self.im.size,rotated=True)
        self.assertEqual(result.text,'primeira\nsegunda  coluna')

    def test_margin_without_removing_text(self):
        rows = [dict(self.rows[0],y=.012,h=.012),*self.rows[1:]]
        read = ocr_reading.from_regions('Vision',rows,self.im.size)
        self.assertEqual(orientacao.margin_break(read),1)
        rows.insert(1,dict(self.rows[0],y=.06,h=.03))
        read = ocr_reading.from_regions('Vision',rows,self.im.size)
        self.assertEqual(orientacao.margin_break(read),2)
        normal = ocr_reading.from_regions('Vision',self.rows,self.im.size)
        self.assertEqual(orientacao.margin_break(normal),0)

    @unittest.skipUnless(sys.platform == 'darwin', 'Integração com o auxiliar do macOS')
    def test_vision_reused_in_engine(self):
        engine = Path(__file__).resolve().parents[1]/'core'/'engine.py'
        with tempfile.TemporaryDirectory() as tmp:
            image, out = Path(tmp)/'foto.png', Path(tmp)/'foto.md'
            self.im.save(image)
            for angle in (0,90,180,270):
                rows = orientacao.rotate_regions(self.rows,angle)
                calls = []
                def command(args, **kwargs):
                    if args[-1] == 'rect':
                        return b'[]'
                    if args[0] == 'tesseract':
                        calls.append(args[-1])
                        return ''
                    calls.append('vision')
                    return json.dumps(rows).encode()
                with patch.object(sys,'argv',[str(engine),str(image),str(out)]), \
                        patch('subprocess.check_output',side_effect=command):
                    runpy.run_path(str(engine))
                text = out.read_text(encoding='utf8')
                self.assertEqual(calls,['vision','tsv','tsv','tsv','tsv'])
                self.assertIn('\n'.join(r['text'] for r in self.rows),text)
                self.assertEqual('giro horário' in text, bool(angle))
                self.assertIn(review.FOOTER,text)

    def test_sparse_or_ambiguous(self):
        self.assertEqual(orientacao.vision_angle(self.rows[:2][::-1],self.im.size),0)
        blocks = [dict(r,h=.5,span=.02) for r in self.rows]
        with patch('orientacao.probe',return_value=None) as probe:
            self.assertIsNone(orientacao.choose(self.im,blocks,None))
            probe.assert_called_once()

    @patch('orientacao.subprocess.check_output')
    def test_osd_guard(self, command):
        command.return_value=b'Rotate: 180\nOrientation confidence: 1.8\n'
        self.assertIsNone(orientacao.probe(self.im))
        command.return_value=b'Rotate: 270\r\nOrientation confidence: 12.2\r\n'
        self.assertEqual(orientacao.probe(self.im),270)
        command.side_effect=FileNotFoundError()
        self.assertIsNone(orientacao.probe(self.im))

    @patch('orientacao.probe',return_value=90)
    def test_tesseract_fallback(self, probe):
        for vertical in (False,True):
            rows = [dict(r,w=.01 if vertical else .25) for r in self.rows]
            first = ocr_reading.from_regions('Tesseract',rows,self.im.size)
            self.assertEqual(orientacao.choose(self.im,[],first),90 if vertical else 0)
        probe.assert_called_once()

    def test_lost_coverage(self):
        def reading(words,conf):
            return ocr_reading.from_regions('teste',[dict(self.rows[0],text=words,confidence=conf)],self.im.size)
        full=reading(' '.join('teste'+a+b for a in 'abcdefgh' for b in 'abcdef'),.4)
        self.assertTrue(orientacao.lost_text(full,reading('ruído',.2)))
        self.assertFalse(orientacao.lost_text(full,reading('texto preciso',.95)))
