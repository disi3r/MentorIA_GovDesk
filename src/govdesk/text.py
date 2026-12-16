"""Text normalisation for Spanish-language retrieval and intent matching.

Deliberately dependency-free. The stemmer is a crude prefix truncation, which
is enough to match "registrar"/"registro" or "negocio"/"negocios" on a small
municipal corpus; swap it out before indexing anything large.
"""

from __future__ import annotations

import re
import unicodedata

_TOKEN = re.compile(r"[a-z0-9]+")
_STEM_LENGTH = 6

STOPWORDS = frozenset(
    """
    a al algo ante aqui asi aun cada como con cual cuales cuando cuanto cuanta
    cuantos cuantas de del desde donde dos el ella ellos en entre era es esa ese
    eso esta estan estas este esto estos fue ha hace hacer hago hay la las le les
    lo los mas me mi mis muy necesito ni no nos o os otra otro para pero por
    porque puede puedo que quien quiero quisiera se ser si sin sobre son su sus
    tambien te tengo tiene tienen toda todo todos tu un una uno unas unos usted
    va y ya yo debo deseo favor hola gracias buenas buenos tardes saber pasa pueden hay que
    """.split()
)


def normalize(text: str) -> str:
    """Lower-case and strip diacritics ("Averías" -> "averias")."""
    decomposed = unicodedata.normalize("NFD", text.lower())
    return "".join(ch for ch in decomposed if unicodedata.category(ch) != "Mn")


def words(text: str) -> list[str]:
    """Normalised words, stopwords included."""
    return _TOKEN.findall(normalize(text))


def stem(word: str) -> str:
    return word[:_STEM_LENGTH]


def tokenize(text: str) -> list[str]:
    """Stemmed content terms, stopwords removed."""
    return [stem(w) for w in words(text) if w not in STOPWORDS and len(w) > 1]
