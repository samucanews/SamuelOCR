"""Matrículas fictícias para conferir apresentação e limites de privacidade."""
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import matricula
import nomenclatura as n
import organizar
import review

HEADER='2º Ofício de Registro de Imóveis\nMatrícula nº 02.345 Livro nº 2\n'
BODY=('Imóvel: Apartamento n. 24, situado na Rua das Acácias, n. 31, bairro Centro, '
      'neste município de Vila Azul/MG, área privativa principal de 53,0000m2, '
      'área privativa acessória de 1,5500mz, área privativa total de 54,5500m?.\n')
OWNER='Proprietária: Empresa Exemplo com sede na Rua Estranha, 123.\nRegistro anterior: Matrícula 99.999 Livro 2\n'
RAW='## Página 1\n'+HEADER+BODY+OWNER+'## Página 2\n'+HEADER+'Área de 1.203,11m2.'
TITLE='Matrícula 02.345 - Rua das Acácias, 31 - Apto 24 - Centro - Vila Azul MG'


class Matricula(unittest.TestCase):
    def title(self,text,level='detalhado'):
        return n.describe(*n.classify(text),level)

    def test_three_levels(self):
        for level,title in [('discreto','Matrícula'),('descritivo','Matrícula 02.345'),('detalhado',TITLE)]:
            self.assertEqual(self.title(RAW,level),title)

    def test_context(self):
        raw=HEADER+BODY+'Frente de 10m e lateral de 15 m. Volume 3m³. Código 1mz. Muros de 8m?.'
        text=matricula.reading(raw)
        self.assertIn('53,0000 m²',text)
        self.assertIn('1,5500 m²',text)
        self.assertIn('54,5500 m²',text)
        self.assertIn('Unidade provável',text)
        self.assertIn('Frente de 10m e lateral de 15 m. Volume 3m³. Código 1mz. Muros de 8m?.',text)

    def test_not_a_sheet(self):
        for text in ['Matrícula escolar 55\nÁrea de 15m2', 'Conta de energia\nÁrea de 100m2','Certidão de nascimento\nMatrícula 12345\nÁrea de 15m2']:
            self.assertFalse(matricula.reading(text))
            self.assertNotEqual(n.classify(text)[0],'Matrícula')

    def test_original_preserved(self):
        alt='<details><summary>Alternativa</summary>\nMatrícula 000 Livro 2\nImóvel: Rua Errada, 92\n</details>'
        raw=RAW+'\n'+alt
        md=review.render('ficha.pdf',raw,[])
        self.assertIn(raw,md.partition('## Transcrição bruta (auditoria)')[2])
        self.assertIn('1.203,11 m²',md.partition('## Transcrição bruta')[0])
        self.assertEqual(self.title(md),TITLE)
        self.assertEqual(len(list(inteligente.pages(md))),2)
        compact=inteligente.compact_source(md)
        self.assertEqual(compact.count(matricula.READING),1)
        self.assertNotIn('Rua Errada',compact)
        self.assertNotIn('1,5500mz',compact)

    def test_prior_current(self):
        self.assertEqual(self.title(HEADER+BODY+'Registro anterior:\nMatrícula 999 Livro 2'),TITLE)
        self.assertEqual(self.title(HEADER+BODY+'Matrícula 999 Livro 2'),'Matrícula')
        self.assertEqual(self.title(HEADER+BODY+'AV-2-99.999. Protocolo 11'),'Matrícula')
        self.assertEqual(self.title(HEADER+BODY+'CNM 123456.2.0001111-22'),'Matrícula')

    def test_never_use_parties(self):
        for desc in ['Imóvel: casa sem endereço.\n','Imóvel: lote 10, confronta com Rua Errada, 99.\n',
                     'Imóvel: Rua Um, 5 e Rua Dois, 6.\n', '']:
            self.assertEqual(self.title(HEADER+desc+OWNER),'Matrícula 02.345')
        self.assertEqual(self.title(HEADER+BODY+BODY),'Matrícula 02.345')

    def test_limit(self):
        text=HEADER+BODY.replace('das Acácias','das Acácias do Parque Municipal da Cidade Nova').replace('Centro','Bairro Grande e Muito Comprido')
        title=self.title(text)
        self.assertLessEqual(len(title),120)
        self.assertIn('Apto 24',title)
        self.assertEqual(n.title_limit('CNH','detalhado'),50)
        self.assertEqual(n.title_limit('Matrícula','discreto'),50)

    def test_collisions_and_organize(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            src=root/'a.pdf'
            src.write_bytes(b'pdf')
            md=root/'teste.md'
            md.write_text(review.render(src,RAW,[]),encoding='utf8')
            rows=[(1,src,md)]
            target=n.plan(rows,'detalhado')[0]
            self.assertEqual(target.name,TITLE+'.md')
            target.touch()
            self.assertEqual(n.plan(rows,'detalhado')[0].name,TITLE+' - 2º RI.md')
            items,failed=organizar.prepare([src],'copy','detalhado',root/'log',lambda p:md.read_text(encoding='utf8'))
            self.assertFalse(failed)
            self.assertEqual(organizar.plan(items,'copy')[0].name,TITLE+'.pdf')
            self.assertEqual(src.read_bytes(),b'pdf')

    def test_smart(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp)
            a,b=root/'a.pdf',root/'b.pdf'
            a.write_bytes(b'a')
            b.write_bytes(b'b')
            for files in ([a],[a,b]):
                calls=[]
                def convert(path):
                    calls.append(path)
                    return review.render(path,RAW if path==a else 'Arquivo de controle',[])
                report,failed=inteligente.run(files,convert,naming=lambda rows,folder:n.plan(rows,'detalhado',folder))
                self.assertEqual(calls,files)
                self.assertFalse(failed)
                result=report.read_text(encoding='utf8')
                self.assertEqual(result.count(matricula.READING),1)
                self.assertIn('54,5500 m²',result)
                if len(files)>1:
                    self.assertIn('01 - '+TITLE+'.md',result)

    BOX=('Registro de Imóveis\nMatricula REGISTRO GERAL LIVRO 2\n'
         '0 2 . 3 45 Vila Azul - MG\n')
    HOUSE=('IM VEL: CASA 03 situada na Rua das Flores nº 71, do Bair-\n'
           'ro Centro, deste municipio, com área de 45m2.\n')
    ACT='AV-2- 02.345 - Prot. 54.321: Vila Azul, 11 de abril.\n'

    def test_accents_audit(self):
        raw=self.BOX+self.HOUSE+'Nivel 3 - Residencial. Nome: Municipio Alves.\n'+self.ACT
        md=review.render('a.pdf',raw,[])
        before,_,after=md.partition('## Transcrição bruta')
        self.assertIn(raw,after)
        for result in [before,inteligente.compact_source(md)]:
            self.assertIn('deste município',result)
            self.assertIn('Matrícula REGISTRO',result)
            self.assertIn('Nível 3',result)
            self.assertIn('Municipio Alves',result)
        self.assertIn('neste município',matricula.reading(HEADER+'Imovel: neste municipio.'))

    def test_box_house(self):
        raw=self.BOX+self.HOUSE+OWNER+self.ACT
        self.assertEqual(self.title(raw),'Matrícula 02.345 - Rua das Flores, 71 - Casa 03 - Centro - Vila Azul MG')
        self.assertEqual(self.title(raw,'discreto'),'Matrícula')
        self.assertEqual(self.title(raw,'descritivo'),'Matrícula 02.345')
        self.assertNotIn('Vila Azul',self.title(raw.replace('deste municipio','área urbana')))

    def test_box_conflicts(self):
        raw=self.BOX+self.HOUSE
        for text in [raw,raw+raw,raw+self.ACT.replace('02.345','99.321'),
                     raw+self.ACT+'R-1- 11.111\n', 'Registro anterior:\n'+raw+self.ACT]:
            self.assertEqual(self.title(text),'Matrícula')
        self.assertIn('número',n.warning('Matrícula','detalhado','Matrícula'))
        self.assertFalse(n.warning('Matrícula','discreto','Matrícula'))

    def test_lot_prioritizes_description(self):
        desc='IMÓVEL: Lote de terreno de nº 22 da quadra nº 15-B (quinze "B") do Bairro Centro, com área de 400m2.\n'
        raw=self.BOX+desc+OWNER+self.ACT+'Duas casas na Rua Um nºs 43 e 45. Matrícula encerrada.'
        expected='Matrícula 02.345 - Lote 22 - Quadra 15-B - Centro'
        self.assertEqual(self.title(raw),expected)
        wrong=raw.replace('15-B','15-D')
        self.assertEqual(self.title(wrong),'Matrícula 02.345')
        alt='<details><summary>Alternativa</summary>\n'+desc+'</details>'
        self.assertEqual(self.title(wrong+alt),expected)
        self.assertEqual(self.title(wrong+alt.replace('22','23')),'Matrícula 02.345')
        self.assertNotIn('Lote',self.title(raw+raw.replace('22','23')))

    def test_contextual_spelling_and_line_breaks(self):
        raw=HEADER+('IM VEL: Casa no Bair-\r\nro Centro, neste mu-\nnicipio.\n'
                    'da Matricula nº 03.111 e da matricula\noriginária. Nivel 7 - Caixa d’água.\n'
                    'Área priva~\ntiva principal de 12, 50m?, área priva-\nt i va total de 13,00m2.\n'
                    'Vila, unicípio. Dou fé. CPF 123-\n45. Nome: Ana-\nMaria. Rua Municipio.\n')
        md=review.render('casa.pdf',raw,[])
        head,_,audit=md.partition('## Transcrição bruta')
        self.assertIn(raw,audit)
        for shown in [head,inteligente.compact_source(md)]:
            for expected in ['IMÓVEL: Casa no Bairro Centro, neste município.',
                             'da Matrícula nº 03.111','da matrícula\noriginária','Nível 7',
                             'privativa principal de 12,50 m²','privativa total de 13,00 m²',
                             'Vila, município. Dou fé.', '123-\n45','Ana-\nMaria','Rua Municipio']:
                self.assertIn(expected,shown)

    def test_probable_units_and_ambiguous_numbers(self):
        for marker in ("'",'’','ª','%','*','?','z'):
            text=matricula.reading(HEADER+f'Área total construída de 1.234,0050m{marker}.')
            self.assertIn('1.234,0050 m²',text)
            self.assertIn('Unidade provável',text)
            self.assertFalse(matricula.reading(HEADER+f'Área de frente de 8m{marker}.'))
        raw=HEADER+'Área de 42, OOm2 e área de 12 34rn2. Área de 12,30m?. Área de 12,80m?.'
        text=matricula.reading(raw)
        self.assertIn('Medida com dígitos',text)
        self.assertIn('42, OOm2 e área de 12 34rn2',text)
        self.assertIn('12,30 m². Área de 12,80 m²',text)
        self.assertNotIn('42,00',text)

    def test_keep_unconfirmed_spellings(self):
        raw=HEADER+'Imovel: em Vila Bêla, rua Nova-\nLisboa.\nNome: Municipio. Livro 8. Lote 01-\nB.\n'
        self.assertIn(raw.replace('Imovel','Imóvel'),matricula.reading(raw))
        self.assertFalse(matricula.reading('Ficha de escola\nMatricula nº 20\nÁrea de 20m?.'))

    def test_inline_ficha_spaced_and_previous(self):
        raw=('Registro de Imóveis\nMATRÍCULA: 02 . 345 FICHA: 12 F\n'+BODY+
             'REGISTRO ANTERIOR: Matrícula 99.999, Livro 02\nAv-2-02. 345 - Prot. 11.220\n'
             'MATRICULA: 02.345 FICHA: 02\n')
        self.assertEqual(self.title(raw),TITLE)
        self.assertEqual(self.title(raw,'descritivo'),'Matrícula 02.345')
        self.assertEqual(self.title(raw+'AV-5-55 . 123 - Prot. 12\n'),'Matrícula')
        self.assertEqual(self.title(raw+'Matrícula: 99.333 Ficha 5\n'),'Matrícula')
        self.assertEqual(self.title(raw.replace('02 . 345','0 2 . 3 4 5')),TITLE)

    def test_same_property_only(self):
        raw=('Registro de Imóveis\nMATRÍCULA: 02.345 FICHA: 01\n'
             'IMÓVEL: Apartamento 51, com área privativa 12, Acácias, de 40m2.\n'
             'Proprietário: Exemplo\nR-1-02.345\n')
        ref=('Matrícula 02.345, referente ao imóvel situado na Rua das Acácias, '
             'n.º 51 / Apto. 12, nesta cidade de Vila Azul/MG.')
        self.assertEqual(self.title(raw+ref),'Matrícula 02.345 - Rua das Acácias, 51 - Apto 12 - Vila Azul MG')
        for wrong in (ref.replace('02.345','99.999'),ref.replace('Apto. 12','Apto. 22'),
                      ref.replace('Acácias','Palmeiras'),ref.replace('imóvel situado','titular residente')):
            self.assertEqual(self.title(raw+wrong),'Matrícula 02.345')
        self.assertEqual(self.title(raw+ref+'\n'+ref.replace('51','60')),'Matrícula 02.345')

    def test_iptu_levels(self):
        for city in ('Vila Nova','Porto Azul'):
            raw=(f'Prefeitura de {city}\nIPTU\nExercício: 2026\nInscrição imobiliária: 001.234.056-7\n'
                 'Contribuinte: Pessoa Exemplo\nEndereço de correspondência: Rua Errada, 11\n'
                 'Endereço do imóvel: Avenida Central, 23\nGuia: 999999')
            self.assertEqual(self.title(raw,'discreto'),'IPTU')
            self.assertEqual(self.title(raw,'descritivo'),'IPTU 001.234.056-7')
            self.assertEqual(self.title(raw),'IPTU 001.234.056-7 - 2026 - Avenida Central, 23')
            self.assertEqual(self.title(raw+'\nÍndice cadastral: 990001'),'IPTU')
            self.assertEqual(self.title(raw.replace('Endereço do imóvel','Endereço do titular')),
                             'IPTU 001.234.056-7 - 2026')

    def test_iptu_identifiers(self):
        for label,value,expected in [
            ('Índice cadastral','001002H003X','001002H003X'),
            ('Inscricao cadastral','001.002-3','001.002-3'),
            ('Cadastro imobiliário','000 123/04','000123-04'),
            ('Código do imóvel','005689','005689'),
            ('Inscr. Imob.','003-055','003-055')]:
            raw='Imposto Predial e Territorial Urbano\n'+label+'\n'+value
            self.assertEqual(self.title(raw),'IPTU '+expected)
        for line in ['CPF: 000.000.000-00','Guia: 000087','Inscrição municipal: 000555',
                     'Inscrição imobiliária: 123.456.789-00','Cadastro imobiliário: 000000',
                     'Código do imóvel: 05?78','Índice cadastral: 001233\nÍndice cadastral: 001234']:
            self.assertEqual(self.title('IPTU\n'+line),'IPTU')

    def test_iptu_batch_privacy_and_collision(self):
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp).resolve()
            a,b=root/'a.pdf',root/'b.pdf'
            a.write_bytes(b'a')
            b.write_bytes(b'b')
            def convert(path):
                return review.render(path,'IPTU\nInscrição do imóvel: 001234\nExercício: 2026',[])
            report,errors=inteligente.run([a,b],convert,naming=lambda rows,d:n.plan(rows,'detalhado',d))
            self.assertFalse(errors)
            self.assertIn('02 - IPTU 001234 - 2026.md',report.read_text(encoding='utf8'))
            items,errors=organizar.prepare([a,b],'copy','detalhado',root,convert)
            self.assertFalse(errors)
            self.assertEqual([x.name for x in organizar.plan(items,'copy')],
                             ['IPTU 001234 - 2026.pdf','IPTU 001234 - 2026 (2).pdf'])
