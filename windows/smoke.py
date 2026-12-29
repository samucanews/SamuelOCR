import sys
import sys,tempfile
from pathlib import Path
sys.path.insert(0,sys.argv[1])
import launch
from PIL import Image,ImageDraw,ImageFont
launch.configure()
import subprocess,os
langs=subprocess.check_output([str(Path(os.environ['PATH'].split(os.pathsep)[0])/'tesseract.exe'),'--list-langs'],encoding='utf8',errors='replace')
assert {'por','eng'}.issubset(langs.splitlines()), 'Modelos de idioma ausentes'
with tempfile.TemporaryDirectory() as tmp:
    folder=Path(tmp)
    im=Image.new('RGB',(1600,420),'white')
    ImageDraw.Draw(im).text((70,120),'Documento de teste 12345',font=ImageFont.truetype('arial.ttf',76),fill='black')
    for name in ('foto de ação.png','documento.pdf'):
        file=folder/name
        im.save(file)
        txt=launch.convert(file)
        assert '12345' in txt, 'OCR não reconheceu o teste'
        first=launch.save(file,txt)
        assert first!=launch.save(file,txt)
    html=folder/'exemplo.html'
    html.write_text('<h1>Exemplo 98765</h1>',encoding='utf8')
    assert '98765' in launch.convert(html)
    sys.path.insert(0,str(launch.CORE))
    import inteligente
    report,errors=inteligente.run([html,first])
    assert not errors and '98765' in report.read_text(encoding='utf8')
print('PDF, imagem, HTML e cópias numeradas OK')
