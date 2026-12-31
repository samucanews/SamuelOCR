"""Valida a distribuição sem depender do Explorador ou do Finder."""
import zipfile,sys,tempfile,subprocess
from pathlib import Path
from build import BASE,build,VERSION,APP_TITLE
sys.path.insert(0,str(BASE/'windows'))
from launch import save
with tempfile.TemporaryDirectory() as temp:
    original=Path(temp)/'Ação teste.md'
    original.write_text('original')
    assert save(original,'novo').name=='Ação teste (2).md'
    assert save(original,'outro').name=='Ação teste (3).md'
    assert original.read_text()=='original'
for platform in ('windows','macos'):
    build(platform)
    file=BASE/'dist'/(f'SamuelOCR-{VERSION}-'+platform+'.zip')
    with zipfile.ZipFile(file) as z:
        assert not z.testzip()
        assert z.read(file.stem+'/LEIA-ME.txt').decode('utf8').startswith(APP_TITLE+' • ')
        for doc in ('LICENSE','THIRD_PARTY_NOTICES.txt'):
            assert z.read(file.stem+'/'+doc)==(BASE/doc).read_bytes()
        for name in z.namelist():
            assert Path(name).suffix in ('.py','.msix','.cmd','.command','.txt','.swift','.wflow','.plist','')
            if name.endswith('.py'):compile(z.read(name),name,'exec')
        for module in (BASE/'core').glob('*.py'):
            assert z.read(file.stem+'/Recursos/'+module.name)==module.read_bytes()
subprocess.run([sys.executable,BASE/'core'/'testes.py'],check=True)
subprocess.run([sys.executable,BASE/'tests'/'lotes_mistos.py'],check=True)
print('Arquivos originais preservados e módulos verificados nos dois ZIPs.')
