"""Microsoft Presidio with its default recognizers and spaCy's large English model."""

from presidio_analyzer import AnalyzerEngine

from . import Span


def load():
    engine = AnalyzerEngine()

    def predict(text):
        found = engine.analyze(text, language="en")
        return [Span(r.start, r.end, r.entity_type, r.score) for r in found]

    return predict
