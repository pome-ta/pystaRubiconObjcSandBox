from functools import partial

from typing import TypedDict, TypeVar  # use in Annotations

from .storyboard_prototype import PrototypeTableViewCell

__all__: list[str] = [
  'CellPrototype',
  'create_prototype_decorator',
]

T = TypeVar('T', bound=PrototypeTableViewCell)


class CellPrototype(TypedDict):
  cellClass: type[PrototypeTableViewCell]
  identifier: str


def _add_prototype(
  identifier: str,
  prototypes: list[CellPrototype],
):

  def _create_reuse_dict(cellClass):
    prototypes.append({
      'cellClass': cellClass,
      'identifier': identifier,
    })
    return cellClass

  return _create_reuse_dict


def create_prototype_decorator(prototypes: list[CellPrototype]):
  return partial(_add_prototype, prototypes=prototypes)

