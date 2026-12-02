from pathlib import Path

CURRENT_DIR = Path(__file__).resolve().parent
TARGET_NAME = 'UIKitCatalogCreatingAndCustomizingViewsAndControls'

target_path = next(
  (parent / target_name
   for parent in current_dir.parents if (parent / target_name).is_dir()),
  None,
)


def hoge(uri: str | Path) -> Path:
  return Path(ROOT, uri)

