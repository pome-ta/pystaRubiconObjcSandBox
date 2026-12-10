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

import ctypes

from pyrubicon.objc import (
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
  at,
  Block,
  NSObject,
)  # api
from pyrubicon.objc import (
  send_super,
  objc_id,
)  # runtime
from pyrubicon.objc import NSInteger  # types  # use in Annotations
# todo: `NSNumber.numberWithInt_(0)` ?
from pyrubicon.objc.api import NSNumber

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit.UIView import UIViewAutoresizing
from objc_frameworks.UIKit.UICollectionLayoutList import UICollectionLayoutListAppearance

from rbedge.extension import add_extension

from py_utils.localizableStrings import localizedString

# --- import controllers
ButtonViewController = 'ButtonViewController'
MenuButtonViewController = 'MenuButtonViewController'
DefaultPageControlViewController = 'DefaultPageControlViewController'
CustomPageControlViewController = 'CustomPageControlViewController'
DefaultSearchBarViewController = 'DefaultSearchBarViewController'
SegmentedControlViewController = 'SegmentedControlViewController'
ActivityIndicatorViewController = 'ActivityIndicatorViewController'

from rbedge import pdbr

UIViewController = ObjCClass('UIViewController')

UICollectionView = ObjCClass('UICollectionView')
# --- configureCollectionView
UICollectionLayoutListConfiguration = ObjCClass(
  'UICollectionLayoutListConfiguration')
UICollectionViewCompositionalLayout = ObjCClass(
  'UICollectionViewCompositionalLayout')
# --- configureDataSource
UICollectionViewCellRegistration = ObjCClass(
  'UICollectionViewCellRegistration')
UICollectionViewListCell = ObjCClass('UICollectionViewListCell')
UICollectionViewDiffableDataSource = ObjCClass(
  'UICollectionViewDiffableDataSource')
NSDiffableDataSourceSectionSnapshot = ObjCClass(
  'NSDiffableDataSourceSectionSnapshot')

#
NSDiffableDataSourceSnapshot = ObjCClass('NSDiffableDataSourceSnapshot')


class OutlineItem(NSObject):

  title: ObjCInstance | str = objc_property()
  imageName: ObjCInstance | str | None = objc_property()
  storyboardName: ObjCInstance | str | None = objc_property()
  subitems: ObjCInstance | list | None = objc_property()

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    #print(f'\t\t- {NSStringFromClass(__class__)}: dealloc')
    pass

  @objc_method
  def initWithTitle_imageName_storyboardName_subitems_(
    self,
    title,
    imageName,
    storyboardName,
    subitems,
  ) -> ObjCInstance:
    self = ObjCInstance(send_super(
      __class__,
      self,
      'init',
      restype=objc_id,
    ))
    #print(f'\t{NSStringFromClass(__class__)}: initWithTitle_imageName_storyboardName_subitems_')
    if self is None:
      return

    self.title = title
    self.imageName = imageName
    self.storyboardName = storyboardName
    self.subitems = subitems

    return self


class OutlineViewController(UIViewController):

  dataSource: UICollectionViewDiffableDataSource = objc_property()
  outlineCollectionView: UICollectionView = objc_property()
  menuItems: ObjCInstance | list = objc_property()

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t- {NSStringFromClass(__class__)}: dealloc')
    pass

  @objc_method
  def initWithNibName_bundle_(
    self,
    nibNameOrNil,
    nibBundleOrNil,
  ) -> ObjCInstance:

    super_args = [
      nibNameOrNil,
      nibBundleOrNil,
    ]
    super_argtypes = [
      objc_id,
      objc_id,
    ]

    self = ObjCInstance(
      send_super(
        __class__,
        self,
        'initWithNibName:bundle:',
        *super_args,
        restype=objc_id,
        argtypes=super_argtypes,
      ))
    #print(f'\t{NSStringFromClass(__class__)}: initWithNibName_bundle_')
    if self is None:
      return None

    self.menuItems = []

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

    self.configureMenuItems()

    # --- collectionView
    self.configureCollectionView()
    self.configureDataSource()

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
    #pdbr.state(self.outlineCollectionView)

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

  # todo: 取り回し要検討
  @objc_method
  def configureMenuItems(self) -> None:
    # UIButtonのグループ化対象を決定します
    buttonItems = [
      OutlineItem.alloc().initWithTitle(
        localizedString('ButtonsTitle'),
        imageName='rectangle',
        storyboardName=ButtonViewController,
        subitems=None,
      ),
      OutlineItem.alloc().initWithTitle(
        localizedString('MenuButtonsTitle'),
        imageName='list.bullet.rectangle',
        storyboardName=MenuButtonViewController,
        subitems=None,
      ),
    ]
    # iPadでは、UIButtonsに対してUIPointerInteractionが適用されます
    # todo: 未実装

    controlsSubItems = [
      OutlineItem.alloc().initWithTitle(
        localizedString('ButtonsTitle'),
        imageName='rectangle.on.rectangle',
        storyboardName=None,
        subitems=buttonItems,
      ),
      OutlineItem.alloc().initWithTitle(
        localizedString('PageControlTitle'),
        imageName='photo.on.rectangle',
        storyboardName=None,
        subitems=[
          OutlineItem.alloc().initWithTitle(
            localizedString('DefaultPageControlTitle'),
            imageName=None,
            storyboardName=DefaultPageControlViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('CustomPageControlTitle'),
            imageName=None,
            storyboardName=CustomPageControlViewController,
            subitems=None,
          ),
        ],
      ),
      OutlineItem.alloc().initWithTitle(
        localizedString('SearchBarsTitle'),
        imageName='magnifyingglass',
        storyboardName=None,
        subitems=[
          OutlineItem.alloc().initWithTitle(
            localizedString('DefaultSearchBarTitle'),
            imageName=None,
            storyboardName=DefaultSearchBarViewController,
            subitems=None,
          ),
        ],
      ),
      OutlineItem.alloc().initWithTitle(
        localizedString('SegmentedControlsTitle'),
        imageName='square.split.3x1',
        storyboardName=SegmentedControlViewController,
        subitems=None,
      ),
    ]
    controlsOutlineItem = OutlineItem.alloc().initWithTitle(
      localizedString('Controls'),
      imageName='slider.horizontal.3',
      storyboardName=None,
      subitems=controlsSubItems,
    )
    viewsOutlineItem = OutlineItem.alloc().initWithTitle(
      localizedString('Views'),
      imageName='rectangle.stack.person.crop',
      storyboardName=None,
      subitems=[
        OutlineItem.alloc().initWithTitle(
          localizedString('ActivityIndicatorsTitle'),
          imageName=None,
          storyboardName=ActivityIndicatorViewController,
          subitems=None,
        )
      ],
    )
    pickersOutlineItem = []
    '''
    self.menuItems = [
      controlsOutlineItem,
      viewsOutlineItem,
      #pickersOutlineItem,
    ]
    '''
    self.menuItems = [
      OutlineItem.alloc().initWithTitle(
        localizedString('Controls'),
        imageName='slider.horizontal.3',
        storyboardName=None,
        subitems=None,
      ),
      OutlineItem.alloc().initWithTitle(
        localizedString('DefaultPageControlTitle'),
        imageName='slider.horizontal.3',
        storyboardName=None,
        subitems=None,
      ),
    ]

  # MARK: - UICollectionViewDiffableDataSource
  @objc_method
  def configureCollectionView(self) -> None:
    collectionView = UICollectionView.alloc().initWithFrame(
      self.view.bounds,
      collectionViewLayout=self.generateLayout(),
    )
    self.view.addSubview_(collectionView)
    autoresizingMask = UIViewAutoresizing.flexibleWidth | UIViewAutoresizing.flexibleHeight
    collectionView.autoresizingMask = autoresizingMask

    self.outlineCollectionView = collectionView

  @objc_method
  def configureDataSource(self) -> None:
    '''
    @Block
    def containerCellRegistrationHandler(
      _cell: objc_id,
      _indexPath: objc_id,
      _menuItem: objc_id,
    ) -> None:
      cell = ObjCInstance(_cell)
      indexPath = ObjCInstance(_indexPath)
      menuItem = ObjCInstance(_menuItem)
      #print(cell)
      # 開閉
      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title
      cell.contentConfiguration = contentConfiguration
    '''

    def containerCellRegistrationHandler(
      cell: ObjCInstance,
      indexPath: ObjCInstance,
      menuItem: ObjCInstance,
    ) -> None:
      '''
      cell = ObjCInstance(_cell)
      indexPath = ObjCInstance(_indexPath)
      menuItem = ObjCInstance(_menuItem)
      '''
      #print(cell)
      # 開閉
      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title
      cell.contentConfiguration = contentConfiguration

    containerCellRegistration = UICollectionViewCellRegistration.registrationWithCellClass(
      UICollectionViewListCell,
      configurationHandler=containerCellRegistrationHandler,
    )
    '''
    @Block
    def cellRegistrationHandler(
      _cell: objc_id,
      _indexPath: objc_id,
      _menuItem: objc_id,
    ) -> None:
      cell = ObjCInstance(_cell)
      indexPath = ObjCInstance(_indexPath)
      menuItem = ObjCInstance(_menuItem)
      #print(cell)
      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title
      cell.contentConfiguration = contentConfiguration
    '''

    def cellRegistrationHandler(
      cell: ObjCInstance,
      indexPath: ObjCInstance,
      menuItem: ObjCInstance,
    ) -> None:
      '''
      cell = ObjCInstance(_cell)
      indexPath = ObjCInstance(_indexPath)
      menuItem = ObjCInstance(_menuItem)
      '''
      #print(cell)
      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title
      cell.contentConfiguration = contentConfiguration

    cellRegistration = UICollectionViewCellRegistration.registrationWithCellClass(
      UICollectionViewListCell,
      configurationHandler=cellRegistrationHandler,
    )

    @Block
    def _dataSourceCellProvider(
      _collectionView: objc_id,
      _indexPath: objc_id,
      _item: objc_id,
    ) -> objc_id:
      collectionView = ObjCInstance(_collectionView)
      indexPath = ObjCInstance(_indexPath)
      item = ObjCInstance(_item)

      # セルを返す
      '''
      cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
        cellRegistration,
        indexPath=indexPath,
        item=item,
      ) if item.subitems is None else collectionView.dequeueConfiguredReusableCellWithRegistration(
        cellRegistration,
        indexPath=indexPath,
        item=item,
      )
      '''
      cell: UICollectionViewListCell
      if item.subitems is None:
        cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
          cellRegistration,
          forIndexPath=indexPath,
          item=item,
        )
      else:
        cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
          containerCellRegistration,
          forIndexPath=indexPath,
          item=item,
        )
      return cell.ptr

    def dataSourceCellProvider(
      collectionView: ObjCInstance,
      indexPath: ObjCInstance,
      item: ObjCInstance,
    ) -> ObjCInstance:
      '''
      collectionView = ObjCInstance(_collectionView)
      indexPath = ObjCInstance(_indexPath)
      item = ObjCInstance(_item)
      '''

      # セルを返す
      '''
      cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
        cellRegistration,
        indexPath=indexPath,
        item=item,
      ) if item.subitems is None else collectionView.dequeueConfiguredReusableCellWithRegistration(
        cellRegistration,
        indexPath=indexPath,
        item=item,
      )
      '''
      '''
      cell: UICollectionViewListCell
      if item.subitems is None:
        cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
          cellRegistration,
          forIndexPath=indexPath,
          item=item,
        )
      else:
        cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
          containerCellRegistration,
          forIndexPath=indexPath,
          item=item,
        )
      return cell
      '''
      if item.subitems is None:
        return collectionView.dequeueConfiguredReusableCellWithRegistration(
          cellRegistration,
          forIndexPath=indexPath,
          item=item,
        )
      else:
        return collectionView.dequeueConfiguredReusableCellWithRegistration(
          containerCellRegistration,
          forIndexPath=indexPath,
          item=item,
        )

    def predataSourceCellProvider(
      collectionView: ObjCInstance,
      indexPath: ObjCInstance,
      item: ObjCInstance,
    ) -> ObjCInstance:
      return collectionView.dequeueConfiguredReusableCellWithRegistration(
        containerCellRegistration,
        forIndexPath=indexPath,
        item=item,
      )

    #self.dataSource = UICollectionViewDiffableDataSource.alloc().initWithCollectionView(self.outlineCollectionView,cellProvider=dataSourceCellProvider,)

    self.dataSource = UICollectionViewDiffableDataSource.alloc(
    ).initWithCollectionView(
      self.outlineCollectionView,
      cellProvider=dataSourceCellProvider,
    )

    snapshot = self.initialSnapshot()

    #pdbr.state(snapshot)

    #self.dataSource.applySnapshot_toSection_animatingDifferences_(snapshot, '0', False)
    #self.dataSource.applySnapshot_toSection_animatingDifferences_(snapshot, '0', False)

  @objc_method
  def generateLayout(self) -> ObjCInstance:
    appearance = UICollectionLayoutListAppearance.sidebar
    listConfiguration = UICollectionLayoutListConfiguration.alloc(
    ).initWithAppearance_(appearance)
    layout = UICollectionViewCompositionalLayout.layoutWithListConfiguration_(
      listConfiguration)
    return layout

  @objc_method
  def initialSnapshot(self) -> ObjCInstance:
    #snapshot = NSDiffableDataSourceSectionSnapshot.new()
    snapshot = NSDiffableDataSourceSnapshot.new()

    def addItems_toParent_(
      menuItems: list[OutlineItem],
      parent: OutlineItem | None,
    ) -> None:
      snapshot.appendItems_intoParentItem_(menuItems, parent)
      for menuItem in menuItems:
        if menuItem.subitems is not None:
          addItems_toParent_(menuItem.subitems, menuItem)

    #addItems_toParent_(self.menuItems, None)

    #snapshot.appendSectionsWithIdentifiers_()
    #snapshot.appendItemsWithIdentifiers_intoSectionWithIdentifier_(self.menuItems)

    return snapshot


def main() -> None:

  from rbedge.app import App
  from objc_frameworks.UIKit import UIModalPresentationStyle

  #main_vc = OutlineViewController.alloc().initWithNibName_bundle_(None, None)
  main_vc = OutlineViewController.new()

  #presentation_style = UIModalPresentationStyle.fullScreen
  presentation_style = UIModalPresentationStyle.pageSheet

  app = App.alloc().initWithViewController_(main_vc)
  app.presentWithStyle_(presentation_style)


if __name__ == '__main__':

  main()

  try:
    import gc
    gc.collect()
  except Exception as e:
    print('--- collect: error')
    print(f'{e}')

