"""Gabaritos sintéticos de captura, privacidade, reexportação e contexto."""
from pathlib import Path
import os
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

from PIL import Image,TiffImagePlugin

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'core'))
import inteligente
import metadados as m
import pacote
import review

KEY = 'SAMUELOCR_METADADOS'
GPS = {1:'S',2:(12,30,0),3:'W',4:(43,15,0)}
EXIF = {36867:'2025:01:20 15:00:00',36881:'-03:00',34855:200,33434:0.01,
        33437:2.8,37386:50,42036:'Lente teste'}
BASE = {271:'Marca',272:'Modelo',274:6,305:'Editor',315:'Autor secreto',42033:'SERIAL'}


class MetadataTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(os.environ,{KEY:''})
        env.start()
        self.addCleanup(env.stop)
        root = tempfile.TemporaryDirectory()
        self.addCleanup(root.cleanup)
        self.root = Path(root.name)

    def sample(self,name='a.jpg',tags=EXIF):
        path = self.root/name
        path.write_bytes(name.encode())
        return review.render(path,'## Página 1\n\nCarta de 1888',[],
                             metadata=m.photo((320,240),BASE,tags,GPS))

    def test_jpeg_real_exif(self):
        rational = TiffImagePlugin.IFDRational
        exif = Image.Exif()
        exif[271] = 'Marca'
        exif[34665] = {36867:EXIF[36867],36881:'-03:00',34855:200}
        exif[34853] = {1:'S',2:tuple(map(rational,GPS[2])),3:'W',4:tuple(map(rational,GPS[4]))}
        p = self.root/'foto.jpg'
        Image.new('RGB',(320,240)).save(p,exif=exif)
        before = p.read_bytes()
        with Image.open(p) as image:
            fields = m.image_fields(image)
            self.assertNotIn('GPS EXIF',fields)
            self.assertEqual(fields['Captura EXIF'],'2025-01-20 15:00:00-03:00')
            self.assertEqual(fields['Ajustes EXIF'],'ISO 200')
            os.environ[KEY]='gps'
            self.assertIn('-12.500000',m.image_fields(image)['GPS EXIF'])
        self.assertEqual(before,p.read_bytes())

    def test_hemispheres_and_limits(self):
        for ns in 'NS':
            for ew in 'EW':
                expected = 'latitude '+('-' if ns=='S' else '')+'12.500000, longitude '+('-' if ew=='W' else '')+'43.250000'
                self.assertEqual(m.gps({**GPS,1:ns,3:ew}),expected)
        for bad in [{},{1:'N',2:0},{**GPS,2:(90,1,0)},{**GPS,4:(0,60,0)},
                    {**GPS,1:'W'},{**GPS,4:float('nan')},{**GPS,4:181}]:
            self.assertFalse(m.gps(bad))

    def test_sensitive_fields(self):
        text = self.sample()
        for value in ('GPS EXIF','Autor secreto','SERIAL','Editor',str(self.root),'Modificação no sistema'):
            self.assertNotIn(value,text)
        for value in ('ISO 200','f/2.8','50 mm','Lente teste','320 × 240','2025-01-20'):
            self.assertIn(value,text)
        self.assertNotIn('2025',list(inteligente.pages(text))[0][1])
        os.environ[KEY]='gps,autoria,software,sistema'
        private = self.sample()
        for value in ('GPS EXIF','Autor secreto','Editor','Modificação no sistema'):
            self.assertIn(value,private)
        self.assertNotIn('SERIAL',private)
        os.environ[KEY]=''
        self.assertEqual(pacote.redact(private),text)

    def test_reuse_and_zip(self):
        os.environ[KEY]='gps,autoria'
        private = self.sample()
        p = self.root/'antigo.md'
        p.write_text(private,encoding='utf8')
        z = self.root/'lote.zip'
        with zipfile.ZipFile(z,'w') as archive:
            archive.writestr('antigo.md',private)
        os.environ[KEY]=''
        for paths in ([p],[z],[p,z]):
            report,errors = inteligente.run(paths)
            self.assertEqual(errors,0)
            for item in report.parent.glob('*.md'):
                text = item.read_text(encoding='utf8')
                self.assertNotIn('Autor secreto',text)
                self.assertNotIn('-12.500000',text)
                self.assertIn('Carta de 1888',text)

    def test_dates(self):
        for value in ['2025:02:29 18:30:00','D:9999','D:20240230160000','',None]:
            self.assertFalse(m.stamp(value))
        self.assertEqual(m.stamp("D:20240229150000-03'00'"),'2024-02-29 15:00:00-03:00')
        self.assertEqual(m.stamp('2024-02-29T12:00:00Z'),'2024-02-29 12:00:00+00:00')
        self.assertIn('sem fuso',m.stamp(EXIF[36867],'fora'))
        self.assertNotIn('Captura EXIF',self.sample(tags={}))

    def test_batch_order_timezones_and_missing(self):
        files = []
        for i,offset in enumerate(['-03:00','+02:00','',None]):
            p = self.root/f'{i}.md'
            p.write_text(self.sample(f'{i}.jpg',{} if offset is None else {**EXIF,36881:offset}),encoding='utf8')
            files.append(p)
        report,err = inteligente.run(files)
        self.assertFalse(err)
        text = report.read_text(encoding='utf8')
        chronology = text.split('## Cronologia das fotografias')[1].split('\n## ')[0]
        self.assertLess(chronology.index('Arquivo 02'),chronology.index('Arquivo 01'))
        self.assertIn('Sem fuso',chronology)
        self.assertIn('Mesmo modelo informado · Modelo',chronology)
        self.assertIn('Sem captura informada — Arquivo 04',chronology)
        self.assertNotIn('1888',chronology)
        self.assertIn('possíveis divergências — 0',text)

    def test_office(self):
        for suffix in ('.docx','.xlsx','.pptx'):
            p = self.root/('arquivo'+suffix)
            with zipfile.ZipFile(p,'w') as z:
                z.writestr('docProps/core.xml','<core><title>Título X</title><creator>Ana</creator>'
                           '<created>2020-01-02T14:00:00Z</created><lastModifiedBy>Bia</lastModifiedBy></core>')
                z.writestr('docProps/app.xml','<app><Application>Editor</Application></app>')
            self.assertIn('Criação interna · Office',m.section(p))
            self.assertNotIn('Ana',m.section(p))
            self.assertNotIn('Título X',m.section(p))
            with patch.dict(os.environ,{KEY:'autoria,software,titulo'}):
                fields = m.section(p)
                for value in ('Ana','Bia','Título X','Editor'):
                    self.assertIn(value,fields)

    def test_invalid_metadata(self):
        p = self.root/'quebrado.xlsx'
        p.write_bytes(b'bad')
        self.assertIn('Arquivo — XLSX',m.section(p))
        self.assertIn('texto preservado',review.render(p,'texto preservado',[]))
        self.assertFalse(m.safe('/Users/privado'))
        self.assertFalse(m.safe('C:\\Local\\teste'))
        self.assertFalse(m.safe('<script>'))
        self.assertNotIn('\n',m.safe('Modelo\n## Página 2'))

    def test_pdf(self):
        class Doc:
            def get_metadata_value(self,key):
                return {'CreationDate':'D:20001224140000Z','ModDate':'D:20100201',
                        'Author':'Autor privado','Producer':'Editor'}.get(key,'')
        fields = m.pdf_fields(Doc())
        self.assertEqual(fields['Modificação interna · PDF'],'2010-02-01')
        self.assertNotIn('Autor',fields)
        with patch.dict(os.environ,{KEY:'autoria'}):
            self.assertEqual(m.pdf_fields(Doc())['Autor'],'Autor privado')

    def test_separate_dates_of_copies(self):
        os.environ[KEY]='sistema'
        a,b = self.root/'a.jpg',self.root/'b.jpg'
        a.write_bytes(b'copy')
        b.write_bytes(a.read_bytes())
        os.utime(a,(1000,1000))
        os.utime(b,(2000,2000))
        calls = []
        def convert(path):
            calls.append(path)
            return review.render(path,'Texto preservado',[],metadata=m.photo((2,2),{},{},{}))
        report,err = inteligente.run([a,b],convert)
        self.assertEqual((err,calls),(0,[a]))
        self.assertIn('00:16:40',(report.parent/'01 - a.md').read_text(encoding='utf8'))
        self.assertIn('00:33:20',(report.parent/'02 - b.md').read_text(encoding='utf8'))

    def test_reimport_incomplete(self):
        text = self.sample().replace('2025-01-20 15:00:00-03:00','2025:01:20 15:00:00')
        events = []
        m.collect(text,'Arquivo 01',events)
        self.assertIsNone(events[0][1].tzinfo)
        self.assertFalse(m.safe('folder/path'))
        self.assertIn('f/1.8',m.safe('Lens f/1.8'))
        self.assertNotIn('latitude',m.filter_export('## Metadados do arquivo\n\n- GPS EXIF — latitude 1'))

    def test_heic_properties(self):
        info = {'PixelWidth':120,'PixelHeight':250,'{GPS}':{'LatitudeRef':'S','LongitudeRef':'E',
                'Latitude':30.25,'Longitude':10},'{Exif}':{'DateTimeOriginal':EXIF[36867]}}
        with patch('metadados_mac.properties',return_value=info):
            self.assertNotIn('GPS EXIF',m.heic_fields(self.root))
            os.environ[KEY]='gps'
            self.assertEqual(m.heic_fields(self.root)['GPS EXIF'],'latitude -30.250000, longitude 10.000000')

    @unittest.skipUnless(sys.platform=='darwin','Fluxo de imagem do Mac')
    def test_temporary_pixels_and_space_fallback(self):
        import errno
        import runpy
        engine = Path(__file__).resolve().parents[1]/'core'/'engine.py'
        src,dst = self.root/'teste.png',self.root/'teste.md'
        Image.new('RGB',(1000,420),'white').save(src)
        original = Image.Image.save
        levels = []
        def save(image,path,*args,**kwargs):
            if Path(path).name!='page.png':
                return original(image,path,*args,**kwargs)
            levels.append(kwargs.get('compress_level'))
            if len(levels)==1:
                raise OSError(errno.ENOSPC,'Sem espaço')
            original(image,path,*args,**kwargs)
            with Image.open(path) as png:
                self.assertEqual(image.tobytes(),png.tobytes())
        def command(args,**kwargs):
            return '' if args[0]=='tesseract' else b'[]'
        with patch.object(sys,'argv',[str(engine),str(src),str(dst)]), \
                patch.object(Image.Image,'save',save), \
                patch('subprocess.check_output',side_effect=command):
            runpy.run_path(str(engine))
        self.assertEqual(levels[:3],[0,1,0])
        self.assertIn('Resolução original',dst.read_text(encoding='utf8'))
