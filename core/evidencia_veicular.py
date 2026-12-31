"""Ordenação conservadora. Cada mecanismo conta uma vez por leitura."""
from collections import defaultdict

import numpy as np

_VARIANTS = {'cinza','contraste','linha inferior cinza','linha inferior contraste',
             '6%','7%','8%','9%','canal azul','tinta','faixa central'}


def quality(gray):
    a = np.asarray(gray.convert('L'),dtype=float)
    low,high = np.percentile(a,(5,95))
    if min(a.shape)<12 or high-low<35 or np.abs(np.diff(a,axis=1)).mean()<2:
        return ' · imagem fraca'
    return ''


class Evidence:
    def __init__(self):
        self.votes = defaultdict(set)

    def add(self,key,title):
        # Somente recortes com origem conhecida. Uma nova versão do mesmo
        # recorte não transforma uma leitura em confirmação independente.
        if 'imagem fraca' in title:
            return
        for item in title.split(' · ')[-1].split(' / '):
            for engine in ('Apple Vision','Tesseract','RapidOCR'):
                if item.startswith(engine+' ') and item[len(engine)+1:] in _VARIANTS:
                    self.votes[key].add((engine,item[len(engine)+1:]))

    def choose(self,keys,common=()):
        ranks = {}
        for key in keys:
            votes = self.votes.get(key,set())
            engines = {engine for engine,_ in votes}
            repeated = len(votes)
            if repeated>=2:
                ranks[key] = (len(engines),key in common,repeated)
        if not ranks:
            return None,''
        best = max(ranks.values())
        winners = [k for k,v in ranks.items() if v==best]
        if len(winners)!=1:
            return None,''
        engines,both,count = best
        reason = f'{count} releituras em {engines} mecanismos' if engines>1 else f'{count} tratamentos do mesmo OCR'
        if both:
            reason += ', também no outro campo'
        return winners[0],' · [PROVÁVEL] '+reason
