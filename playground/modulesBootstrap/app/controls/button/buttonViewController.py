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
A view controller that demonstrates how to use `UIButton`.
 The buttons are created using storyboards, but each of the system buttons can be created in code by
 using the UIButton.init(type buttonType: UIButtonType) initializer.
 
 > `UIButton` の使用方法を示すビューコントローラです。
 > ボタンはストーリーボードを使用して作成されていますが、各システムボタンは UIButton.init(type buttonType: UIButtonType) イニシャライザを使用することで、コードから作成することもできます。
 
 
 See the UIButton interface for a comprehensive list of the various UIButtonType values.
 > さまざまな UIButtonType 値の包括的な一覧については、UIButton インターフェースを参照してください。

"""

import ctypes
from enum import Enum

from pyrubicon.objc import (
  Block,
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
)  # api
from pyrubicon.objc import (
  SEL,
  send_super,
  objc_id,
)  # runtime

from application import baseTableViewController
from controls.button.storyboard_buttonViewController import prototypes as test_prototypes
from py_utils.localizableStrings import localizedString


class ButtonKind(Enum):
  buttonSystem = 'buttonSystem'
  buttonDetailDisclosure = 'buttonDetailDisclosure'
  buttonSystemAddContact = 'buttonSystemAddContact'
  buttonClose = 'buttonClose'
  buttonStyleGray = 'buttonStyleGray'
  buttonStyleTinted = 'buttonStyleTinted'
  buttonStyleFilled = 'buttonStyleFilled'
  buttonCornerStyle = 'buttonCornerStyle'
  buttonToggle = 'buttonToggle'
  buttonTitleColor = 'buttonTitleColor'
  buttonImage = 'buttonImage'
  buttonAttrText = 'buttonAttrText'
  buttonSymbol = 'buttonSymbol'
  buttonLargeSymbol = 'buttonLargeSymbol'
  buttonTextSymbol = 'buttonTextSymbol'
  buttonSymbolText = 'buttonSymbolText'
  buttonMultiTitle = 'buttonMultiTitle'
  buttonBackground = 'buttonBackground'
  addToCartButton = 'addToCartButton'
  buttonUpdateActivityHandler = 'buttonUpdateActivityHandler'
  buttonUpdateHandler = 'buttonUpdateHandler'
  buttonImageUpdateHandler = 'buttonImageUpdateHandler'


hoge = 1

print('b')
print(localizedString('MenuButtonsTitle'))

