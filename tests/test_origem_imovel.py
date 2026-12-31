"""Casos sintéticos sem dados de clientes."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'core'))
import cnm
import forms
import inteligente
import ocr_reading
import origem_imovel as ri
import review


def sheet(number, origin='Registro anterior 8.431, Livro 3-K, folha 74, 6º Ofício'):
    base = f'1234562{number:07d}'
    return (f'CNM {base}{cnm.dv(base)}\n6º Registro de Imóveis de Vila Modelo - MG\n'
            f'Matrícula {number} Livro 2\n{origin}\n'
            'Casa nº 314 da Rua do Bosque, lote 09 da quadra 18.')


DEED = """## Página 1
ESCRITURA PÚBLICA DE PERMUTA
LIVRO: 82-D
FOLHAS: 17
## Página 2
Casa nº 314 da Rua do Bosque, lote 09 da quadra 18.
Imóvel registrado sob o nº 8.431, Livro 3-K, do 6º Ofício de Registro de Imóveis de Vila Modelo - MG."""
GUIDE = 'Prefeitura Municipal\nIPTU\nRua do Bosque, 344\nNúmero da guia'
GRID = """MATRÍCULA IMÓVEL Registro Anterior
BAIRRO Vila Modelo 8.431
ÍNDICE
09 18 3-K
52.607 LOTE QUADRA SEÇÃO 74
DATA RUA No"""
LINK = 'Possível vínculo pela origem'


class HistoricalCase(unittest.TestCase):
    def batch(self,*texts):
        with tempfile.TemporaryDirectory() as folder:
            paths=[]
            for i,raw in enumerate(texts):
                path=Path(folder)/f'fonte{i}.md'
                path.write_text(review.render('teste',raw,[]),encoding='utf8')
                paths.append(path)
            file,errors=inteligente.run(paths)
            self.assertEqual(errors,0)
            return file.read_text(encoding='utf8').partition('## Fontes e auditoria')[0]

    def test_collision(self):
        result=self.batch(DEED,GUIDE,sheet(8431,''),sheet(52607))
        self.assertIn('Notas · Livro 82-D, folha 17',result)
        self.assertIn('Número coincidente em livros diferentes',result)
        self.assertIn('Arquivo 03, página 1 (matrícula 8.431',result)
        self.assertIn('Arquivo 01, página 2 e Arquivo 04, página 1',result)
        self.assertEqual(result.count(LINK),1)
        self.assertEqual(result.count('Numeração a conferir'),1)
        self.assertIn('IPTU em Arquivo 02, página 1 — 344',result)
        self.assertIn('Outras pendências — 1 ·',result)
        self.assertIn('Campos com possíveis divergências — 0 ·', result)

    def test_generic_titles(self):
        for title in ('Escritura de compra e venda','Escritura pública de cessão',
                      'ESCRITURA DE INVENTÁRIO','ESCRITURA DE RETIFICAÇÃO',
                      'Traslado da escritura de divisão','Escritura de ato não catalogado'):
            with self.subTest(title=title):
                result=self.batch(sheet(52607),DEED.replace('ESCRITURA PÚBLICA DE PERMUTA',title))
                self.assertIn(LINK,result)

    def test_keep_apart(self):
        for change in ('Livro 3-Q','Livro 3','Livro 2','Livro 4-K'):
            self.assertNotIn(LINK,self.batch(DEED.replace('Livro 3-K',change),sheet(52607)))
        for change in ('6º','Vila Modelo','MG','314','quadra 18','ESCRITURA PÚBLICA DE PERMUTA'):
            alternate={'6º':'8º','Vila Modelo':'Outra Cidade','MG':'SP','314':'123','quadra 18':'quadra 9',
                       'ESCRITURA PÚBLICA DE PERMUTA':'RECIBO'}[change]
            with self.subTest(change=change):
                self.assertNotIn(LINK,self.batch(DEED.replace(change,alternate),sheet(52607)))

    def test_ambiguous_or_missing(self):
        self.assertIn('sem origem comparável', self.batch(DEED,sheet(8431,'')))
        result=self.batch(DEED,sheet(52607),sheet(52608))
        self.assertNotIn(LINK,result)
        self.assertIn('mais de uma matrícula candidata',result)
        self.assertEqual(self.batch(sheet(52607),DEED,sheet(52607)).count(LINK),1)
        self.assertNotIn(LINK,self.batch(DEED,sheet(52607).replace('Matrícula 52607','Matrícula 11111')))

    def test_legacy_markdown(self):
        text=sheet(52607,forms.fold(GRID,'Leitura alternativa (Apple Vision)'))
        result=self.batch(DEED,text)
        self.assertIn(LINK,result)
        self.assertIn('folha 74',result)
        self.assertIn('alternativa de Apple Vision',result)
        self.assertIn('confirmar o ofício',result)
        self.assertNotIn('42º RI',result)
        self.assertNotIn(LINK,self.batch(DEED,text.replace('Registro Anterior','Título')))

    def test_position(self):
        cells=[('Matrícula',.06,.04),('IMÓVEL',.4,.04),('Registro anterior',.81,.04),
               ('8.431',.82,.06),('3-K',.82,.08),('52.607',.05,.08),
               ('74',.82,.1),('DATA',.06,.12),('42 Of.',.82,.12)]
        for engine in ('Tesseract','Apple Vision','RapidOCR'):
            data=[dict(text=t,x=x,y=y,h=.02,confidence=.85) for t,x,y in cells]
            reading=ocr_reading.from_regions(engine,data,(800,1200))
            fields=list(ri.positional(reading))
            self.assertEqual(fields,['Matrícula 52.607','Registro anterior 8.431, livro 3-K, folha 74'])
            raw=sheet(52607,'').replace('Matrícula 52607 Livro 2','')+forms.fold('\n'.join(fields),'Colunas da ficha · '+engine)
            self.assertEqual(cnm.check_page(raw).header,'52.607')
            self.assertIn('Registro anterior citado · 8.431',review.render('teste',raw,[]))

    def test_other_documents(self):
        for text in ('Guia do IPTU nº 8.431 Livro 3-K','Registro anterior 8.431, Livro 3-K',
                     'Certidão de casamento\nLivro 3-K, folha 25','Contrato 8.431'):
            self.assertEqual(ri.individual(text),'')

    def test_separate_dates_and_books(self):
        text = """CERTIDÃO DE ESCRITURA
Livro 12-R, folha 23v
Escritura lavrada em 20/02/1998.
Transcrição nº 014.200, Livro 3-J, folha 72, do 5º RI de Porto Novo.
Presente certidão emitida em 13 de novembro de 2024."""
        out = ri.individual(text)
        self.assertIn('Notas · Livro 12-R, folha 23V',out)
        self.assertIn('014.200, Livro 3-J, folha 72',out)
        self.assertIn('Ato · 20/02/1998',out)
        self.assertIn('emissão da certidão · 13/11/2024',out)
        self.assertNotIn('Notas · Livro 3-J',out)

    def test_previous_office_can_differ(self):
        item = sheet(52607,'Registro anterior 8.431, Livro 3-K, folha 74, 5º RI de Porto Azul - MG')
        deed = DEED.replace('6º','5º').replace('Vila Modelo','Porto Azul')
        self.assertIn(LINK,self.batch(deed,item))
        self.assertNotIn(LINK,self.batch(DEED,item))

    def test_same_number_without_physical_or_office(self):
        text = sheet(52607,'Registro anterior 8.431, Livro 3-K')
        result = self.batch(DEED.replace('Casa nº 314 da Rua do Bosque, lote 09 da quadra 18.',''),text)
        self.assertNotIn(LINK,result)
        self.assertIn('faltam evidências',result)

    def test_ambiguous_ocr_does_not_pick_matching_digits(self):
        disputed = sheet(52607)+forms.fold('Registro anterior 8.432, livro 3-K','Apple Vision')
        self.assertNotIn(LINK,self.batch(DEED,disputed))
        self.assertNotIn(LINK,self.batch(DEED,sheet(52607).replace('CNM 123456','CNM 124456')))
