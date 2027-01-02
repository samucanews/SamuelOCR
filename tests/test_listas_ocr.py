"""Listas fictícias com gabarito e leituras complementares."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import inteligente
import listas_ocr as lists
import ocr_reading
import review


def sample(engine='Vision', sides=1, changes=None):
    rows = []
    for side in range(sides):
        for i in range(6):
            data = ['01/01/2021', ('Alice' if not side else 'Aline')+f' Luz {chr(65+i)}',
                    'Serra' if not side else 'Praia']
            for j, text in enumerate(data):
                item = dict(x=(.03,.16,.34)[j]+.5*side, y=.15+i*.1, w=(.09,.12,.09)[j],
                            h=.023, text=text, confidence=.9)
                item.update((changes or {}).get((side,i,j),{}))
                rows.append(item)
    return ocr_reading.from_regions(engine,rows,(1000,800))


def render(*readings):
    return lists.render(readings,0,lists.layout(readings[0]))


class ListTests(unittest.TestCase):
    def test_coverage_before_score_in_both_orders(self):
        a = sample()
        b = sample('Tesseract',changes={(0,2,1):dict(text='')})
        self.assertEqual(lists.select([a,b],[1,90])[0],0)
        self.assertEqual(lists.select([b,a],[90,1])[0],1)
        self.assertEqual(lists.select([a,a],[1,2])[0],1)

    def test_two_sides_single_engine(self):
        left,right = render(sample(sides=2)).split('#### Região direita')
        self.assertEqual(left.count(' | Serra |'),6)
        self.assertEqual(right.count(' | Praia |'),6)
        self.assertNotIn('Aline',left)
        self.assertNotIn('Alice',right)

    def test_no_cross_page_or_cross_row_conflict(self):
        a = sample(sides=2,changes={(1,2,1):dict(text='가나다'),
                                    (0,2,1):dict(text='王明'),
                                    (1,3,0):dict(text='02/01/2021')})
        b = sample('Tesseract',2,{(1,3,0):dict(text='02/01/2021'),
                                  (1,2,1):dict(text='')})
        text = render(a,b)
        self.assertIn('| 王明 | Serra |',text)
        self.assertIn('| 가나다 | Praia |',text)
        self.assertNotIn('divergente',text)

    def test_documents_keep_general_comparison(self):
        a,b = [sample(changes={(0,0,2):dict(text=value)}) for value in
               ('000.000.000-00','111.111.111-11')]
        self.assertIsNone(lists.select([a,b],[10,20]))
        self.assertIsNone(lists.select([sample(),b],[10,20]))

    def test_complementary_rows(self):
        a = sample(changes={(0,0,2):dict(text='')})
        b = sample('Tesseract',changes={(0,4,1):dict(text='')})
        for primary,other in ((a,b),(b,a)):
            text = render(primary,other)
            self.assertIn('Linha completa de '+other.engine,text)
            self.assertEqual(text.count(' | Serra |'),6)
            for letter in 'ABCDEF':
                self.assertIn('Alice Luz '+letter+' | Serra |',text)

    def test_ambiguous_or_sensitive_content(self):
        a = sample(changes={(0,0,2):dict(text='')})
        for key,change in [(1,dict(text='Aline Luz A')), (2,dict(confidence=.2)),
                           (2,dict(y=.20)), (2,dict(h=.13)), (1,dict(w=.25)),
                           (2,dict(text='CPF 000.000.000-00')), (0,dict(text='01/01/2022'))]:
            other = sample('Tesseract',changes={(0,0,key):change})
            self.assertNotIn('Linha completa',render(a,other))

    def test_missing_and_multiline(self):
        a = sample(changes={(0,2,0):dict(text=''),(0,1,2):dict(y=.23),
                            (0,2,2):dict(y=.27,text='Azul')})
        text = render(a)
        self.assertIn('Alice Luz B | Serra Azul',text)
        self.assertIn('Sem associação segura',text)
        self.assertIn('- Alice Luz C',text)
        self.assertIn('Alice Luz D | Serra',text)

    def test_fallback(self):
        for changes in [{(0,0,2):dict(w=None)}, {(0,i,0):dict(text='Título') for i in range(6)},
                        {(0,i,2):dict(text='') for i in range(6)},
                        {(0,0,1):dict(text='CPF RG CNH RENAVAM')}]:
            self.assertIsNone(lists.select([sample(changes=changes)],[100]))

    def test_projection(self):
        a = sample()
        b = lists.unskew(a,(800,1000),90)
        p = b.lines[0][0]
        self.assertAlmostEqual(p.y,.075)
        self.assertAlmostEqual(p.x+p.w/2,.85)

    def test_review_by_side(self):
        a = sample(sides=2,changes={(0,1,1):dict(confidence=.25)})
        b = sample('Tesseract',2,{(1,0,0):dict(text='01/01/2022'),
                                  (0,1,1):dict(text='Alice Luz Be'),
                                  (0,2,0):dict(text='1.1.2021')})
        body = render(a,b)
        self.assertEqual(body.count('Data divergente'),1)
        self.assertIn('alternativa Alice Luz Be (Tesseract',body)
        with tempfile.TemporaryDirectory() as temp:
            p,q = (Path(temp)/name for name in ('a.md','b.md'))
            p.write_text(review.render('a','## Página 1\n\n'+body,[]))
            q.write_text(review.render('b','## Página 1\n\nControle',[]))
            for paths in ([p],[p,q]):
                report,errors = inteligente.run(paths)
                self.assertFalse(errors)
                data = report.read_text()
                self.assertIn('região direita · linha 1 · Data divergente',data)
                self.assertIn('região esquerda · linha 2 · Coluna 2',data)
