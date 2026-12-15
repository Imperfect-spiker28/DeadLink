import importlib


def test_init_has_version() -> None:
    if 'deadlink':
        mod = importlib.import_module('deadlink')
        assert hasattr(mod, '__version__')
