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
from pyrubicon.objc import (
  SEL,
  objc_id,
  send_message,
  send_super,
)  # runtime

from pyrubicon.objc import NSInteger  # types  # use in Annotations
from pyrubicon.objc.api import NSString  # use in Annotations

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit import UIListContentTextAlignment

from .caseElement import CaseElement  # use in Annotations
'''
try:  # `-m` 実行
  from .caseElement import CaseElement  # use in Annotations
except ImportError:  # 単体実行
  from caseElement import CaseElement  # use in Annotations
'''
from rbedge import pdbr

__all__: list[str] = [
  'BaseTableViewController',
]

UITableViewController = ObjCClass('UITableViewController')
UITableViewHeaderFooterView = ObjCClass('UITableViewHeaderFooterView')
UIListContentConfiguration = ObjCClass('UIListContentConfiguration')


class BaseTableViewController(UITableViewController):

  # table view cell のテストケース一覧
  testCells: ObjCInstance | list = objc_property()
  headerFooterViewIdentifier: ObjCInstance | NSString | str = objc_property()

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t\t- {NSStringFromClass(__class__)}: dealloc')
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
    #print(f'\t\t{NSStringFromClass(__class__)}: initWithStyle_')
    if self is None:
      return None

    self.testCells = []
    self.headerFooterViewIdentifier = 'customHeaderFooterView'

    return self

  @objc_method
  def loadView(self) -> None:
    send_super(
      __class__,
      self,
      'loadView',
      restype=None,
    )
    #print(f'\t\t{NSStringFromClass(__class__)}: loadView')

  @objc_method
  def viewDidLoad(self) -> None:
    send_super(
      __class__,
      self,
      'viewDidLoad',
      restype=None,
    )
    #print(f'\t\t{NSStringFromClass(__class__)}: viewDidLoad')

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

  # MARK: - UITableViewDataSource
  @objc_method
  def tableView_numberOfRowsInSection_(
    self,
    tableView,
    section: NSInteger,
  ) -> NSInteger:
    return 1

  @objc_method
  def numberOfSectionsInTableView_(self, tableView) -> NSInteger:
    return len(self.testCells)

  @objc_method
  def tableView_cellForRowAtIndexPath_(
    self,
    tableView,
    indexPath,
  ) -> ObjCInstance:

    cellTest = self.testCells[indexPath.section]

    cell = tableView.dequeueReusableCellWithIdentifier(
      cellTest.cellID,
      forIndexPath=indexPath,
    )
    if (view := cellTest.targetView(cell)):
      #configHandlerName = str(cellTest.configHandlerName)

      #self.performSelector_withObject_(SEL(configHandlerName), view)
      '''
      send_message(
        self,
        SEL(configHandlerName),
        view,
        restype=None,
        argtypes=[
          objc_id,
        ],
      )
      '''
      #cellTest.configHandler_(view)
      pass

    return cell

