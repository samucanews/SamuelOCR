"""Fonte única da versão do SamuelOCR. Ver VERSIONAMENTO.md."""
import re

VERSION = "4.1.0-alpha.10"


def labels(version):
    """Gera o título legível e a versão numérica ordenável do MSIX."""
    match = re.fullmatch(
        r'([1-9][0-9]*)\.(0|[1-9][0-9]*)\.(0|[1-9][0-9]*)'
        r'(?:-(alpha|beta|rc)\.([1-9][0-9]{0,3}))?', version)
    if not match or any(int(part) > 65535 for part in match.groups()[:3]):
        raise ValueError(f'Versão inválida para distribuição: {version}')
    base = version.split('-')[0]
    phase, number = match.groups()[3:]
    if not phase:
        return base, base + '.65535'
    title = {'alpha': 'Alpha', 'beta': 'Beta', 'rc': 'RC'}[phase]
    # A série anterior do menu chegou a 4.1.0.37. Alpha 3 continua em .38.
    revision = {'alpha': 35, 'beta': 20000, 'rc': 40000}[phase] + int(number)
    return f'{base} {title} {number}', f'{base}.{revision}'


DISPLAY_VERSION, MSIX_VERSION = labels(VERSION)
APP_TITLE = f'SamuelOCR {DISPLAY_VERSION}'
TAG = 'v' + VERSION

if __name__ == '__main__':
    print(APP_TITLE)
