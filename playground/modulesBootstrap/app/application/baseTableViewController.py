if __name__ == '__main__':
  try:  # bootstrap for boilerplate to configure local modules
    import bootstrap

  except ModuleNotFoundError as e:
    if (_TARGET_NAME := e.name) != 'bootstrap':
      raise

    import pathlib as _pathlib, runpy as _runpy

    _runpy.run_path(
      next(
        filter(_pathlib.Path.is_file,
               (_dir / f'{_TARGET_NAME}.py'
                for _dir in _pathlib.Path(__file__).resolve().parents)),
        f'{_TARGET_NAME} not found'))
"""
See the LICENSE.txt file for this sample’s licensing information.

Abstract:
A base class used for all UITableViewControllers in this sample app.
> このサンプルアプリ内のすべての UITableViewController で使用される基底クラスです。
"""

import ctypes

from pyrubicon.objc import (
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
)  # api
from pyrubicon.objc.api import NSString  # use in Annotations
from pyrubicon.objc import (
  SEL,
  objc_id,
  send_super,
)  # runtime
from pyrubicon.objc import NSInteger  # types

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit import UIListContentTextAlignment

try:  # todo: `-m` 実行
  from .caseElement import CaseElement  # use in Annotations
except ImportError:  # todo: 単体実行
  from caseElement import CaseElement  # use in Annotations

from rbedge import pdbr

__all__: list[str] = [
  'BaseTableViewController',
]


UITableViewController = ObjCClass('UITableViewController')

class BaseTableViewController(UITableViewController):
  pass


if __name__ == '__main__':
  pass

