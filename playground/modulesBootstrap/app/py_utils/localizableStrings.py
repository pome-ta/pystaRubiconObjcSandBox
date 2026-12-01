import re
from functools import cache
from pathlib import Path
from types import MappingProxyType

__all__ = [
  'localizedString',
]

# todo: 決め打ち
_TARGET_ROOT = Path(__file__).resolve().parents[2]
_TARGET_URI = 'UIKitCatalogCreatingAndCustomizingViewsAndControls/UIKitCatalog/Base.lproj/Localizable.strings'

localizable_path = _TARGET_ROOT / _TARGET_URI

_ENTRY_PATTERN = re.compile(
  r'"(?P<key>(?:\\.|[^"\\])*)"\s*=\s*"(?P<value>(?:\\.|[^"\\])*)"\s*;')


def _parse_strings(path: Path) -> dict[str, str]:
  raw_text = path.read_text(encoding='utf-8')
  no_block_comments = re.sub(
    r'/\*.*?\*/',
    '',
    raw_text,
    flags=re.DOTALL,
  )
  no_comments = re.sub(r'(?m)//.*$', '', no_block_comments)

  return {m['key']: m['value'] for m in _ENTRY_PATTERN.finditer(no_comments)}


@cache
def _load_table(path: Path = localizable_path) -> MappingProxyType[str, str]:
  return MappingProxyType(_parse_strings(path))


def localizedString(key: str) -> str:
  return _load_table().get(key, key)

