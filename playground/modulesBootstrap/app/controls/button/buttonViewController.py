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
from pyrubicon.objc import NSInteger  # types  # use in Annotations

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit import UIControlEvents, UIControlState

from application.baseTableViewController import BaseTableViewController
from application.caseElement import CaseElement
from controls.button.storyboard_buttonViewController import prototypes as test_prototypes
from py_utils.localizableStrings import localizedString

from rbedge import pdbr

UIButtonConfiguration = ObjCClass('UIButtonConfiguration')


# 各ボタンのテーブルビューセルに対するセル識別子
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


class ButtonViewController(BaseTableViewController):

  # MARK: - Properties
  # "Add to Cart" Button
  cartItemCount: NSInteger | int = objc_property(NSInteger)

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t- {NSStringFromClass(__class__)}: dealloc')
    pass

  @objc_method
  def initWithStyle_(self, style: NSInteger) -> ObjCInstance:
    self = ObjCInstance(
      send_super(
        __class__,
        self,
        'initWithStyle:',
        style,
        restype=objc_id,
        argtypes=[
          NSInteger,
        ],
      ))
    #print(f'\t{NSStringFromClass(__class__)}: initWithStyle_')
    if self is None:
      return None

    self.cartItemCount = 0

    return self

  @objc_method
  def loadView(self) -> None:
    send_super(
      __class__,
      self,
      'loadView',
      restype=None,
    )
    #print(f'\t{NSStringFromClass(__class__)}: loadView')

  @objc_method
  def viewDidLoad(self) -> None:
    send_super(
      __class__,
      self,
      'viewDidLoad',
      restype=None,
    )
    #print(f'\t{NSStringFromClass(__class__)}: viewDidLoad')
    # --- Navigation
    self.navigationItem.title = NSStringFromClass(__class__)

    [
      self.tableView.registerClass(
        prototype['cellClass'],
        forCellReuseIdentifier=prototype['identifier'],
      ) for prototype in test_prototypes
    ]

    # --- View
    self.testCells.addObjectsFromArray_([
      CaseElement.alloc().initWithTitle(
        localizedString('AddContactTitle'),
        cellID=ButtonKind.buttonSystemAddContact.value,
        #configHandlerName='configureSystemContactAddButton:',
        configHandler=self.configureSystemContactAddButton_,
      ),
      CaseElement.alloc().initWithTitle(
        localizedString('DetailDisclosureTitle'),
        cellID=ButtonKind.buttonDetailDisclosure.value,
        #configHandlerName='configureSystemDetailDisclosureButton:',
        configHandler=self.configureSystemDetailDisclosureButton_,
      ),
      CaseElement.alloc().initWithTitle(
        localizedString('GrayTitle'),
        cellID=ButtonKind.buttonStyleGray.value,
        #configHandlerName='configureStyleGrayButton:',
        configHandler=self.configureStyleGrayButton_,
      ),
    ])

  @objc_method
  def viewWillAppear_(self, animated: bool) -> None:
    send_super(
      __class__,
      self,
      'viewWillAppear:',
      animated,
      restype=None,
      argtypes=[
        ctypes.c_bool,
      ],
    )
    #print(f'\t{NSStringFromClass(__class__)}: viewWillAppear_')

  @objc_method
  def viewDidAppear_(self, animated: bool) -> None:
    send_super(
      __class__,
      self,
      'viewDidAppear:',
      animated,
      restype=None,
      argtypes=[
        ctypes.c_bool,
      ],
    )
    #print(f'\t{NSStringFromClass(__class__)}: viewDidAppear_')

  @objc_method
  def viewWillDisappear_(self, animated: bool) -> None:
    send_super(
      __class__,
      self,
      'viewWillDisappear:',
      animated,
      restype=None,
      argtypes=[
        ctypes.c_bool,
      ],
    )
    #print(f'\t{NSStringFromClass(__class__)}: viewWillDisappear_')

  @objc_method
  def viewDidDisappear_(self, animated: bool) -> None:
    send_super(
      __class__,
      self,
      'viewDidDisappear:',
      animated,
      restype=None,
      argtypes=[
        ctypes.c_bool,
      ],
    )
    #print(f'\t{NSStringFromClass(__class__)}: viewDidDisappear_')
  @objc_method
  def didReceiveMemoryWarning(self) -> None:
    send_super(
      __class__,
      self,
      'didReceiveMemoryWarning',
      restype=None,
    )
    print(f'\t{NSStringFromClass(__class__)}: didReceiveMemoryWarning')

  # --- extension
  # xxx: extension 別にしたい
  @objc_method
  def configureStyleGrayButton_(self, button) -> None:
    print('configureStyleGrayButton')
    config = UIButtonConfiguration.grayButtonConfiguration()
    button.configuration = config

    title = localizedString('Button')
    state = UIControlState.normal
    button.setTitle_forState_(title, state)

    # xxx: `toolTip` 挙動未確認
    button.toolTip = localizedString('GrayStyleButtonToolTipTitle')

    button.addTarget_action_forControlEvents_(
      self,
      SEL('buttonClicked:'),
      UIControlEvents.touchUpInside,
    )

  @objc_method
  def configureSystemContactAddButton_(self, button) -> None:
    #print('configureSystemContactAddButton')
    button.addTarget(
      self,
      action=SEL('buttonClicked:'),
      forControlEvents=UIControlEvents.touchUpInside,
    )

  @objc_method
  def configureSystemDetailDisclosureButton_(self, button) -> None:
    #print('configureSystemDetailDisclosureButton')
    button.addTarget(
      self,
      action=SEL('buttonClicked:'),
      forControlEvents=UIControlEvents.touchUpInside,
    )

  # MARK: - Button Actions
  @objc_method
  def buttonClicked_(self, sender) -> None:
    print(f'Button was clicked.{sender}')

  @objc_method
  def toggleButtonClicked_(self, sender) -> None:
    print(f'Toggle action: {sender}')


if __name__ == '__main__':

  from rbedge.app import App
  from objc_frameworks.UIKit import UIModalPresentationStyle, UITableViewStyle

  table_style = UITableViewStyle.grouped

  main_vc = ButtonViewController.alloc().initWithStyle_(table_style)

  #presentation_style = UIModalPresentationStyle.fullScreen
  presentation_style = UIModalPresentationStyle.pageSheet

  app = App.alloc().initWithViewController_(main_vc)
  app.presentWithStyle_(presentation_style)

  try:
    import gc
    gc.collect()
  except Exception as e:
    print('--- collect: error')
    print(f'{e}')

