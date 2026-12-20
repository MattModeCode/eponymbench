from ._token_classifier import load_token_classifier


def load():
    return load_token_classifier("privacy_filter")
