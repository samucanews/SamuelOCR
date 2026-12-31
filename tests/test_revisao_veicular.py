"""Regressão com dados fictícios e OCR simulado em regiões conhecidas."""
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import campos_veiculares as fields
import forms
import nomes_veiculares as names
import ocr_reading
import placas
import vinculos_veiculares as links
from test_vinculos_veiculares import batch, DOC, OWNER, CPF, OTHER


def cpf_crop(number):
    return forms.fold('CPF: '+number,'Recorte veicular · CPF · Teste')


def layout(confidence=.25):
    rows = [dict(text=word,x=x,y=.4,h=.04,w=.14,confidence=c)
            for word,x,c in [('ANA',.1,1),('TESTE',.26,confidence),('LIMA',.42,1)]]
    return ocr_reading.from_regions('Teste',rows,(1000,500))


class Review(unittest.TestCase):
    def test_partial(self):
        raw=DOC+OWNER[:-1]+'8'+cpf_crop('12345678909')
        self.assertIn('Candidato preferencial',str(list(fields.cpf_rows(raw,'teste'))))
        self.assertIn('[PROVÁVEL] '+CPF,links.report(raw))
        groups,_,_,alerts,linked,profiles,*_=batch(raw,'Recado sem identificação')
        self.assertIn('Vínculo documental parcial',profiles)
        self.assertEqual(linked,{1})
        self.assertNotIn(CPF,str(groups))
        self.assertNotIn('ANA TESTE',str(profiles.get('Dados por pessoa')))
        self.assertIn('candidato preferencial',str(alerts))

    def test_no_preference(self):
        invalid=DOC+OWNER[:-1]+'8'
        for raw in (DOC+OWNER+cpf_crop('52998224725'),invalid+cpf_crop('52998224725'),
                    invalid+cpf_crop('12345678909')+cpf_crop('52998224725'),
                    invalid+cpf_crop('12345678901'),invalid+'\nCPF '+OTHER+cpf_crop('12345678909')):
            self.assertIsNone(fields.preferred_cpf(raw))

    def test_local_name(self):
        raw=DOC+OWNER
        with tempfile.TemporaryDirectory() as folder,patch.object(names,'read') as reader:
            reader.return_value=[('Teste','ANA TESTE LIRA')]
            extra=names.recover(raw,[(layout(),Image.new('L',(1000,500)))],folder,None)
            self.assertEqual(reader.call_count,4)
        self.assertIn('ANA TESTE LIRA',links.report(raw+extra))
        result=batch(raw+extra,DOC+'NOME\nMARIA LIRA\nCPF: '+OTHER)
        self.assertIn('grafias diferentes',str(result[3]))
        self.assertNotIn('ANA TESTE LIRA',str(result[5]['Dados por pessoa']))
        self.assertNotIn(links.SURNAMES,result[5])

    def test_unreliable_and_company(self):
        label='Recorte veicular · Nome · Teste 6%'
        text='LOJA FICTICIA LTDA\nLOJA FICTICIO LTDA'
        raw=DOC+'NOME ANTERIOR\nLOJA FICTICIA LTDA'
        self.assertNotIn('FICTICIO',links.report(raw+forms.fold(text,label)))
        self.assertIn('FICTICIO',links.report(raw+forms.fold(text,label+' / Teste 8%')))

    def test_no_unnecessary_crop(self):
        with tempfile.TemporaryDirectory() as folder,patch.object(names,'read') as reader:
            for raw,reading in [(OWNER,layout()),(DOC+OWNER,layout(1)),(DOC+OWNER.replace('ANA','BIA'),layout())]:
                self.assertFalse(names.recover(raw,[(reading,Image.new('L',(1000,500)))],folder,None))
            reader.assert_not_called()

    def test_plate_warning(self):
        _,alerts=placas.check('PLACA ABC1234\nPLACA AB01234','p')
        self.assertIn('fora do padrão',alerts[0])
        self.assertIn('formato compatível',alerts[0])
        self.assertNotIn('formato compatível',str(placas.check('PLACA AB01234','p')[1]))
