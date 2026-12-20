from ..lexicon import with_lexicon
from . import presidio


def load():
    return with_lexicon(presidio.load())
