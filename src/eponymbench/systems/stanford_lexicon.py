from ..lexicon import with_lexicon
from . import stanford


def load():
    return with_lexicon(stanford.load())
