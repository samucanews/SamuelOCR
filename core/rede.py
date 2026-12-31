"""Extrai identificadores técnicos localmente, sem resolver nomes nem abrir URLs."""
import ipaddress
import re
from urllib.parse import urlsplit
import cnhcheck
import veiculos

TOKEN = re.compile(r"""
    (?<![\w@.])
    (?:
      (?P<url>(?:https?://|www\.)[^\s<>"`]+)
    | (?P<bracket>\[[0-9a-f:.]+(?:%[\w.-]+)?\](?::[0-9]+)?)
    | (?<![:-])(?P<mac>[a-f0-9]{2}(?P<sep>[:-])[a-f0-9]{2}(?:(?P=sep)[a-f0-9]{2}){4}|[a-f0-9]{4}(?:\.[a-f0-9]{4}){2})
    | (?<!:)(?P<v4>(?:[0-9]{1,3}\.){3}[0-9]{1,3}(?::[0-9]+)?)
    | (?<!:)(?P<v6>(?:[a-f0-9]{0,4}:){2,8}[a-f0-9:.]*(?:%[\w.-]+)?)
    | (?<!:)(?P<host>(?:[a-z0-9-]+\.)+[a-z]{2,63}|localhost):(?P<hport>[0-9]+)
    | (?P<port>(?:porta?|tcp|udp|dport|sport)\s*[:=/]?\s*([0-9]+)(?:/(?:tcp|udp))?|[0-9]+/(?:tcp|udp))
    )
    (?![\w:]|\.[\w])
""",re.I|re.X)
LABEL=re.compile(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?',re.I|re.ASCII)


def valid_host(host):
    if not host:
        return False
    if ':' in host or re.fullmatch('[0-9.]+',host):
        try:
            ipaddress.ip_address(host)
            return True
        except ValueError:
            return False
    try:
        name=host.rstrip('.').encode('idna').decode('ascii')
    except UnicodeError:
        return False
    return len(name)<=253 and all(LABEL.fullmatch(s) for s in name.split('.'))


def extract(text, table=False):
    codes = {match.span('code') for match in veiculos.security_codes(text)}
    for m in TOKEN.finditer(text):
        if m['host'] and m.span('hport') in codes:
            continue
        value=m[0].rstrip('.,;!')
        if m['url']:
            while value.endswith(')') and value.count(')')>value.count('('):
                value=value[:-1]
            try:
                url=urlsplit(value if '://' in value else '//'+value)
                if not valid_host(url.hostname) or url.netloc.endswith(':'):
                    continue
                port=url.port
            except ValueError:
                continue
            # Não replicar credenciais, parâmetros ou fragmentos no resumo.
            public=value.split('?',1)[0].split('#',1)[0]
            if value.lower().startswith('www.'):
                if not url.hostname or url.hostname.count('.')<2:
                    continue
                if table and not url.path and not port:
                    continue
            if '@' in url.netloc:
                public=public.replace(url.netloc,url.netloc.rsplit('@',1)[1],1)
            yield 'URL',public
            if port is not None:
                yield 'Porta',str(port)
            continue
        if m['mac'] and '.' in value and value.replace('.','').isdigit():
            if not re.search(r'(?i)\bmac\s*[:=]?\s*$',text[:m.start()]):
                continue
        if m['mac']:
            yield 'MAC',value
            continue
        port=None
        if m['port']:
            port=re.search('[0-9]+',value)[0]
        elif m['host']:
            if not valid_host(m['host']):
                continue
            yield 'Domínio',m['host']
            port=m['hport']
        else:
            if m['bracket']:
                value,_,tail=value[1:].partition(']')
                port=tail[1:]
            elif m['v4']:
                value,_,port=value.partition(':')
            try:
                addr=ipaddress.ip_address(value)
            except ValueError:
                continue
            if m['bracket'] and addr.version!=6:
                continue
            yield 'IPv'+str(addr.version),value
        if port:
            yield ('Porta' if len(port)<=5 and int(port)<=65535 else 'Porta [CONFERIR]'),port


MAC_LABEL=re.compile(r'\bMAC(?: address)?\s*[:=]?\s*((?:[a-z0-9@]{2}[:-]){5}[a-z0-9@]{2})\b',re.I)


def lines(text, table=False):
    alternatives=re.findall(r'<details\b[^>]*>.*?</details>',text,re.S|re.I) if 'mac' in text.lower() else []
    text=re.sub(r'<details\b[^>]*>.*?</details>', '',text,flags=re.S|re.I)
    if cnhcheck.recognized(text):
        return []
    output=[]
    for number,line in enumerate(text.splitlines(),1):
        fields=list(dict.fromkeys(extract(line,table)))
        for raw in MAC_LABEL.findall(line):
            if ('MAC',raw) in fields:
                continue
            fields.append(('MAC [CONFERIR]',raw))
            # Só sugerir uma leitura realmente observada com um único caractere diferente.
            candidates={v for alt in alternatives for v in MAC_LABEL.findall(alt)
                        if ('MAC',v) in extract(v) and
                        sum(a!=b for a,b in zip(raw.upper(),v.upper()))==1}
            if len(candidates)==1:
                fields.append(('Alternativa [CONFERIR]',next(iter(candidates))))
        if fields:
            output.append(f'- L{number} — '+' · '.join(f'{k} `{v}`' for k,v in fields))
    return output
