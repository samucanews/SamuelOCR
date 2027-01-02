"""Propriedades do original, separadas do conteúdo e dos cruzamentos."""
from datetime import datetime, timezone
from pathlib import Path
import math
import os
import re

from privacidade import IMAGES

HEADER = '## Metadados do arquivo'
PRIVATE = {'gps': ('GPS EXIF',), 'autoria': ('Autor', 'Última edição por'),
           'titulo': ('Título interno',), 'software': ('Programa', 'Software EXIF'),
           'sistema': ('Criação no sistema', 'Modificação no sistema')}


def enabled(key, *, photo=False):
    if photo and 'SAMUELOCR_FOTOS' in os.environ:
        return key in ('autoria','software') or (key=='gps' and os.environ['SAMUELOCR_FOTOS']=='sensivel')
    return key in os.environ.get('SAMUELOCR_METADADOS', '').split(',')


def filter_export(text, *, extracted=False, photo=False):
    """Reaplicar as escolhas inclusive aos relatórios anteriores e itens de ZIP."""
    if HEADER not in text:
        return text
    hidden = tuple('- '+label+' — ' for key,labels in PRIVATE.items()
                   if not enabled(key,photo=photo) or (extracted and key == 'sistema') for label in labels)
    def clean(match):
        return ''.join(line for line in match[0].splitlines(True) if not line.startswith(hidden))
    return re.sub(r'(?m)^## Metadados do arquivo\r?\n\r?\n(?:- [^\n]*(?:\n|\Z))+', clean, text)


def safe(value):
    if not isinstance(value, str):
        return ''
    text = ' '.join(value.strip('\0').split())
    # Aceitar a notação de abertura de lentes sem liberar caminhos.
    checked = re.sub(r'(?i)\bf/(?=\d)', 'f', text)
    if len(text)>120 or re.search(r'[/\\<>\x00-\x1f\u202a-\u202e\u2066-\u2069]|://',checked):
        return ''
    return re.sub(r'([\[\]*_`|])',r'\\\1',text)


def stamp(value, offset=''):
    """Aceitar somente datas completas. Nunca presumir o fuso da máquina."""
    if not isinstance(value,str):
        return ''
    try:
        if re.fullmatch(r'\d{4}:\d\d:\d\d \d\d:\d\d:\d\d',value):
            value = value[:10].replace(':','-')+value[10:]
            if isinstance(offset,str) and re.fullmatch(r'[+-](?:0\d|1[0-3]):[0-5]\d|[+-]14:00',offset):
                value += offset
        elif value.startswith('D:'):
            m = re.fullmatch(r'D:(\d{4})(\d\d)(\d\d)(?:(\d\d)(\d\d)(\d\d)(Z|[+-]\d\d\x27?\d\d\x27?)?)?',value)
            if not m:
                return ''
            value = '-'.join(m.group(1,2,3))
            if m[4]:
                value += 'T'+':'.join(m.group(4,5,6))+(m[7] or '').replace("'",'')
        if not re.fullmatch(r'\d{4}-\d\d-\d\d(?:[T ]\d\d:\d\d:\d\d(?:\.\d+)?(?:Z|[+-]\d\d:?\d\d)?)?',value):
            return ''
        dt = datetime.fromisoformat(value.replace('Z','+00:00'))
        if len(value)==10:
            return value
        return dt.isoformat(' ',timespec='seconds')+(' (sem fuso)' if dt.tzinfo is None else '')
    except ValueError:
        return ''


def coordinate(value, ref, directions, limit):
    if ref not in tuple(directions):
        raise ValueError()
    if isinstance(value,(tuple,list)):
        deg,minute,second = map(float,value)
        if not (deg>=0 and 0<=minute<60 and 0<=second<60):
            raise ValueError()
        number = deg+minute/60+second/3600
    else:
        number = float(value)
    if not 0<=number<=limit:
        raise ValueError()
    return number if ref==directions[0] else -number


def gps(data):
    try:
        lat = coordinate(data[2],data[1],'NS',90)
        lon = coordinate(data[4],data[3],'EW',180)
        return f'latitude {lat:.6f}, longitude {lon:.6f}'
    except (ValueError,KeyError,TypeError,ArithmeticError):
        return ''


def technical(data):
    result = []
    for tag,label,suffix in [(34855,'ISO ',''),(33437,'f/',''),(33434,'',' s'),(37386,'',' mm')]:
        try:
            number = float(data[tag])
            if math.isfinite(number) and number>0:
                result.append(label+f'{number:g}'+suffix)
        except (ValueError,KeyError,TypeError,ArithmeticError):
            pass
    return ' · '.join(result)


def photo(size, base, exif, location):
    w,h = size
    orientation = base.get(274)
    fields = {'Resolução original': f'{w} × {h} px' if w and h else '',
              'Captura EXIF': stamp(exif.get(36867),exif.get(36881)),
              'Fabricante': safe(base.get(271)), 'Modelo': safe(base.get(272)),
              'Lente': safe(exif.get(42036)), 'Ajustes EXIF': technical(exif),
              'Orientação EXIF': str(orientation) if orientation in range(1,9) else ''}
    if enabled('gps',photo=True):
        fields['GPS EXIF'] = gps(location)
    if enabled('software',photo=True):
        fields['Software EXIF'] = safe(base.get(305))
    if enabled('autoria',photo=True):
        fields['Autor'] = safe(base.get(315))
    return fields


def image_fields(image):
    try:
        base = image.getexif()
        exif = base.get_ifd(34665) if 34665 in base else base
        location = base.get_ifd(34853) if enabled('gps',photo=True) and 34853 in base else {}
        return photo(image.size, base, exif, location)
    except Exception:
        return photo(image.size, {}, {}, {})


def heic_fields(path):
    # No Mac o PNG temporário do sips já pode ter perdido o EXIF.
    try:
        from metadados_mac import properties
        info = properties(path)
        t = info.get('{TIFF}',{})
        e = info.get('{Exif}',{})
        g = info.get('{GPS}',{}) if enabled('gps',photo=True) else {}
        return photo((info.get('PixelWidth'),info.get('PixelHeight')),
                     {271:t.get('Make'),272:t.get('Model'),274:info.get('Orientation'),
                      305:t.get('Software'),315:t.get('Artist')},
                     {36867:e.get('DateTimeOriginal'),36881:e.get('OffsetTimeOriginal'),
                      42036:e.get('LensModel'),34855:(e.get('ISOSpeedRatings') or [None])[0],
                      33437:e.get('FNumber'),33434:e.get('ExposureTime'),37386:e.get('FocalLength')},
                     {1:g.get('LatitudeRef'),2:g.get('Latitude'),3:g.get('LongitudeRef'),4:g.get('Longitude')})
    except Exception:
        return {}


def document_fields(get,source):
    fields = {'Criação interna · '+source: stamp(get('CreationDate')),
              'Modificação interna · '+source: stamp(get('ModDate'))}
    if enabled('titulo'):
        fields['Título interno'] = safe(get('Title'))
    if enabled('software'):
        fields['Programa'] = safe(get('Creator')) or safe(get('Producer'))
    if enabled('autoria'):
        fields['Autor'] = safe(get('Author'))
        if source=='Office':
            fields['Última edição por'] = safe(get('LastEditor'))
    return fields


def pdf_fields(doc):
    try:
        return document_fields(doc.get_metadata_value,'PDF')
    except Exception:
        return {}


def office_fields(path):
    import zipfile
    from xml.etree import ElementTree
    tags = {'created':'CreationDate','modified':'ModDate','title':'Title',
            'creator':'Author','lastModifiedBy':'LastEditor','Application':'Creator'}
    values = {}
    with zipfile.ZipFile(path) as archive:
        names = ['docProps/core.xml']
        if enabled('software'):
            names.append('docProps/app.xml')
        for name in names:
            if name not in archive.namelist() or archive.getinfo(name).file_size>65536:
                continue
            data = archive.read(name).decode('utf-8-sig')
            if '<!' in data:
                continue
            for node in ElementTree.fromstring(data):
                tag = node.tag.split('}')[-1]
                if tag in tags:
                    values[tags[tag]] = node.text
    return document_fields(values.get,'Office')


def section(path, fields=None):
    path = Path(path)
    try:
        stat = path.stat()
        suffix = path.suffix.lower()
        if not re.fullmatch(r'\.[a-z0-9]{1,10}',suffix):
            return ''
        rows = {'Arquivo': f'{suffix[1:].upper()} · {stat.st_size} bytes'}
        if enabled('sistema',photo=suffix in IMAGES):
            rows.update(system_dates(stat))
        if fields is None and suffix in ('.docx','.xlsx','.pptx'):
            try:
                fields = office_fields(path)
            except Exception:
                fields = {}
        rows.update(fields or {})
        return HEADER+'\n\n'+'\n'.join(f'- {key} — {value}' for key,value in rows.items() if value)
    except (OSError,ValueError,OverflowError):
        return ''


def system_dates(stat):
    times = {'Modificação no sistema':stat.st_mtime}
    if hasattr(stat,'st_birthtime'):
        times['Criação no sistema'] = stat.st_birthtime
    return {k:datetime.fromtimestamp(t,timezone.utc).isoformat(' ',timespec='seconds') for k,t in times.items()}


def collect(text,ref,events):
    """Ler só a seção estruturada do relatório, fora da transcrição."""
    if HEADER not in text or 'Gerado pelo SamuelOCR' not in text:
        return
    if 'Itens com texto —' in text and '## Item ZIP ' in text:
        items = re.split(r'(?m)^## Item ZIP (\d+) · [^\n]*\n',text)
        if len(items)>1:
            for number,body in zip(items[1::2],items[2::2]):
                collect(body,ref+' · ZIP '+number,events)
            return
    head = text.partition('## Transcrição bruta (auditoria)')[0]
    block = head.partition(HEADER+'\n\n')[2].split('\n\n',1)[0]
    fields = dict(re.findall(r'(?m)^- ([^\n]+?) — ([^\n]+)$',block))
    if 'Resolução original' not in fields:
        return
    value = fields.get('Captura EXIF','').removesuffix(' (sem fuso)')
    dt = None
    normalized = stamp(value).removesuffix(' (sem fuso)')
    if len(normalized)>=19:
        dt = datetime.fromisoformat(normalized)
    events.append((ref,dt,safe(fields.get('Modelo',''))))


def timeline(events):
    if len(events)<2 or not any(dt for _,dt,_ in events):
        return []
    rows = ['> Horários de captura do EXIF, distintos das datas no texto. '
            'O relógio pode estar incorreto. Proximidade não comprova um evento comum.\n']
    for aware,label in [(True,'Com fuso, em ordem cronológica'),
                        (False,'Sem fuso, em ordem local aproximada')]:
        dated = [(dt,ref,model) for ref,dt,model in events
                 if dt and (dt.tzinfo is not None)==aware]
        if not dated:
            continue
        rows.extend(['### '+label,''])
        for dt,ref,model in sorted(dated):
            rows.append('- '+dt.isoformat(' ',timespec='seconds')+' · '+ref+
                        (' · '+model if model else ''))
        rows.append('')
    missing = [ref for ref,dt,_ in events if not dt]
    if missing:
        rows.append('Sem captura informada — '+', '.join(missing)+'.')
    models = {}
    for ref,_,model in events:
        if model:
            models.setdefault(model,[]).append(ref)
    for model,refs in models.items():
        if len(refs)>1:
            rows.append('- Mesmo modelo informado · '+model+' — '+', '.join(refs)+'.')
    return rows


def refresh_dates(text,path):
    """Cópias de bytes idênticos podem ter datas de sistema diferentes."""
    head,sep,raw = text.partition('## Transcrição bruta (auditoria)')
    if HEADER in head:
        for key,value in system_dates(path.stat()).items():
            head = re.sub(r'(?m)^- '+key+r' — .*$', '- '+key+' — '+value,head,count=1)
    return head+sep+raw
