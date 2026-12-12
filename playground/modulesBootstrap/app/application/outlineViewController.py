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
from enum import Enum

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

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit.UIView import UIViewAutoresizing
from objc_frameworks.UIKit.UICollectionLayoutList import UICollectionLayoutListAppearance
from objc_frameworks.UIKit.UIFontDescriptor import UIFontTextStyle
from objc_frameworks.UIKit.UICellAccessory import UICellAccessoryOutlineDisclosureStyle
from objc_frameworks.UIKit.UIInterface import UIUserInterfaceSizeClass

from rbedge.extension import add_extension

from py_utils.localizableStrings import localizedString

# --- import controllers
ButtonViewController = 'ButtonViewController'
MenuButtonViewController = 'MenuButtonViewController'
PointerInteractionButtonViewController = 'PointerInteractionButtonViewController'
DefaultPageControlViewController = 'DefaultPageControlViewController'
CustomPageControlViewController = 'CustomPageControlViewController'
DefaultSearchBarViewController = 'DefaultSearchBarViewController'
CustomSearchBarViewController = 'CustomSearchBarViewController'
SegmentedControlViewController = 'SegmentedControlViewController'
SliderViewController = 'SliderViewController'
SwitchViewController = 'SwitchViewController'
TextFieldViewController = 'TextFieldViewController'
StepperViewController = 'StepperViewController'
DatePickerController = 'DatePickerController'
ColorPickerViewController = 'ColorPickerViewController'
FontPickerViewController = 'FontPickerViewController'
ImagePickerViewController = 'ImagePickerViewController'
PickerViewController = 'PickerViewController'
ActivityIndicatorViewController = 'ActivityIndicatorViewController'
AlertControllerViewController = 'AlertControllerViewController'
TextViewController = 'TextViewController'
ImageViewController = 'ImageViewController'
SymbolViewController = 'SymbolViewController'
ProgressViewController = 'ProgressViewController'
StackViewController = 'StackViewController'
DefaultToolbarViewController = 'DefaultToolbarViewController'
TintedToolbarViewController = 'TintedToolbarViewController'
CustomToolbarViewController = 'CustomToolbarViewController'
VisualEffectViewController = 'VisualEffectViewController'
WebViewController = 'WebViewController'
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

# --- others
UICellAccessoryDisclosureIndicator = ObjCClass(
  'UICellAccessoryDisclosureIndicator')
UICellAccessoryOutlineDisclosure = ObjCClass(
  'UICellAccessoryOutlineDisclosure')
UIBackgroundConfiguration = ObjCClass('UIBackgroundConfiguration')
UIColor = ObjCClass('UIColor')
UIFont = ObjCClass('UIFont')
UIImage = ObjCClass('UIImage')


class Section(Enum):
  main = 0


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

    # todo: 先に実行: `configureCollectionView`, `configureDataSource` 定義より前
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

    def controls_outline_item() -> OutlineItem:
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
      #if navigationController!.traitCollection.userInterfaceIdiom == .pad
      # xxx: `buttonItems.append(contentsOf:` と、`ontrolsSubItems.append(` の違いはなんだ？
      buttonItems.append(OutlineItem.alloc().initWithTitle(
        localizedString('PointerInteractionButtonsTitle'),
        imageName='rcursorarrow.rays',
        storyboardName=PointerInteractionButtonViewController,
        subitems=None,
      ))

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
            OutlineItem.alloc().initWithTitle(
              localizedString('CustomSearchBarTitle'),
              imageName=None,
              storyboardName=CustomSearchBarViewController,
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
        OutlineItem.alloc().initWithTitle(
          localizedString('SlidersTitle'),
          imageName=None,
          storyboardName=SliderViewController,
          subitems=None,
        ),
        OutlineItem.alloc().initWithTitle(
          localizedString('SwitchesTitle'),
          imageName=None,
          storyboardName=SwitchViewController,
          subitems=None,
        ),
        OutlineItem.alloc().initWithTitle(
          localizedString('TextFieldsTitle'),
          imageName=None,
          storyboardName=TextFieldViewController,
          subitems=None,
        ),
      ]

      # if traitCollection.userInterfaceIdiom != .mac {
      # UIStepper class is not supported when running Mac Catalyst apps in the Mac idiom.
      stepperItem = OutlineItem.alloc().initWithTitle(
        localizedString('SteppersTitle'),
        imageName=None,
        storyboardName=StepperViewController,
        subitems=None,
      )
      controlsSubItems.append(stepperItem)

      return OutlineItem.alloc().initWithTitle(
        localizedString('Controls'),
        imageName='slider.horizontal.3',
        storyboardName=None,
        subitems=controlsSubItems,
      )

    def pickers_outline_item() -> OutlineItem:
      pickerSubItems = [
        OutlineItem.alloc().initWithTitle(
          localizedString('DatePickerTitle'),
          imageName=None,
          storyboardName=DatePickerController,
          subitems=None,
        ),
        OutlineItem.alloc().initWithTitle(
          localizedString('ColorPickerTitle'),
          imageName=None,
          storyboardName=ColorPickerViewController,
          subitems=None,
        ),
        OutlineItem.alloc().initWithTitle(
          localizedString('FontPickerTitle'),
          imageName=None,
          storyboardName=FontPickerViewController,
          subitems=None,
        ),
        OutlineItem.alloc().initWithTitle(
          localizedString('ImagePickerTitle'),
          imageName=None,
          storyboardName=ImagePickerViewController,
          subitems=None,
        ),
      ]

      #if traitCollection.userInterfaceIdiom != .mac {
      # UIPickerView class is not supported when running Mac Catalyst apps in the Mac idiom.
      # To use a picker in macOS, use UIButton with changesSelectionAsPrimaryAction set to "true".
      pickerViewItem = OutlineItem.alloc().initWithTitle(
        localizedString('PickerViewTitle'),
        imageName=None,
        storyboardName=PickerViewController,
        subitems=None,
      )
      pickerSubItems.append(pickerViewItem)
      return OutlineItem.alloc().initWithTitle(
        localizedString('Pickers'),
        imageName='ist.bullet',
        storyboardName=None,
        subitems=pickerSubItems,
      )

    def views_outline_item() -> OutlineItem:
      return OutlineItem.alloc().initWithTitle(
        'Views',
        imageName='rectangle.stack.person.crop',
        storyboardName=None,
        subitems=[
          OutlineItem.alloc().initWithTitle(
            localizedString('ActivityIndicatorsTitle'),
            imageName=None,
            storyboardName=ActivityIndicatorViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('AlertControllersTitle'),
            imageName=None,
            storyboardName=AlertControllerViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('TextViewTitle'),
            imageName=None,
            storyboardName=TextViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('ImagesTitle'),
            imageName='photo',
            storyboardName=None,
            subitems=[
              OutlineItem.alloc().initWithTitle(
                localizedString('ImageViewTitle'),
                imageName=None,
                storyboardName=ImageViewController,
                subitems=None,
              ),
              OutlineItem.alloc().initWithTitle(
                localizedString('SymbolsTitle'),
                imageName=None,
                storyboardName=SymbolViewController,
                subitems=None,
              ),
            ],
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('ProgressViewsTitle'),
            imageName=None,
            storyboardName=ProgressViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('StackViewsTitle'),
            imageName=None,
            storyboardName=StackViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('ToolbarsTitle'),
            imageName='hammer',
            storyboardName=None,
            subitems=[
              OutlineItem.alloc().initWithTitle(
                localizedString('DefaultToolBarTitle'),
                imageName=None,
                storyboardName=DefaultToolbarViewController,
                subitems=None,
              ),
              OutlineItem.alloc().initWithTitle(
                localizedString('TintedToolbarTitle'),
                imageName=None,
                storyboardName=TintedToolbarViewController,
                subitems=None,
              ),
              OutlineItem.alloc().initWithTitle(
                localizedString('CustomToolbarBarTitle'),
                imageName=None,
                storyboardName=CustomToolbarViewController,
                subitems=None,
              ),
            ],
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('VisualEffectTitle'),
            imageName=None,
            storyboardName=VisualEffectViewController,
            subitems=None,
          ),
          OutlineItem.alloc().initWithTitle(
            localizedString('WebViewTitle'),
            imageName=None,
            storyboardName=WebViewController,
            subitems=None,
          ),
        ],
      )

    controlsOutlineItem = controls_outline_item()
    viewsOutlineItem = views_outline_item()
    pickersOutlineItem = pickers_outline_item()
    '''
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

    self.menuItems = [
      controlsOutlineItem,
      viewsOutlineItem,
      #pickersOutlineItem,
    ]
    '''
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
    '''
    self.menuItems = [
      controlsOutlineItem,
      viewsOutlineItem,
      pickersOutlineItem,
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

    # --- Block
    def containerCellRegistrationHandler(
      cell_ptr: objc_id,
      indexPath_ptr: objc_id,
      menuItem_ptr: objc_id,
    ) -> None:
      cell = ObjCInstance(cell_ptr)
      indexPath = ObjCInstance(indexPath_ptr)
      menuItem = ObjCInstance(menuItem_ptr)

      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title

      if (image := menuItem.imageName) is not None:
        contentConfiguration.image = UIImage.systemImageNamed_(image)

      contentConfiguration.textProperties.font = UIFont.preferredFontForTextStyle_(
        UIFontTextStyle.headline)
      cell.contentConfiguration = contentConfiguration

      disclosureOptions = UICellAccessoryOutlineDisclosureStyle.header

      outlineDisclosure = UICellAccessoryOutlineDisclosure.new()
      outlineDisclosure.setStyle_(disclosureOptions)
      cell.accessories = [
        outlineDisclosure,
      ]

      background = UIBackgroundConfiguration.clearConfiguration()
      cell.backgroundConfiguration = background

    def cellRegistrationHandler(
      cell_ptr: objc_id,
      indexPath_ptr: objc_id,
      menuItem_ptr: objc_id,
    ) -> None:
      cell = ObjCInstance(cell_ptr)
      indexPath = ObjCInstance(indexPath_ptr)
      menuItem = ObjCInstance(menuItem_ptr)

      contentConfiguration = cell.defaultContentConfiguration()
      contentConfiguration.text = menuItem.title

      if (image := menuItem.imageName) is not None:
        contentConfiguration.image = UIImage.systemImageNamed_(image)

      cell.contentConfiguration = contentConfiguration

      background = UIBackgroundConfiguration.clearConfiguration()
      cell.backgroundConfiguration = background

      cell.accessories = [] if self.splitViewWantsToShowDetail() else [
        UICellAccessoryDisclosureIndicator.new()
      ]

    def dataSourceCellProvider(
      collectionView_ptr: objc_id,
      indexPath_ptr: objc_id,
      item_ptr: objc_id,
    ) -> objc_id:
      collectionView = ObjCInstance(collectionView_ptr)
      indexPath = ObjCInstance(indexPath_ptr)
      item = ObjCInstance(item_ptr)

      # セルを返す
      cell: UICollectionViewListCell | None = None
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
      return cell.ptr.value  # todo: `objc_id` を返すBlock 処理

    containerCellRegistration = UICollectionViewCellRegistration.registrationWithCellClass(
      UICollectionViewListCell,
      configurationHandler=containerCellRegistrationHandler,
    )
    cellRegistration = UICollectionViewCellRegistration.registrationWithCellClass(
      UICollectionViewListCell,
      configurationHandler=cellRegistrationHandler,
    )

    self.dataSource = UICollectionViewDiffableDataSource.alloc(
    ).initWithCollectionView(
      self.outlineCollectionView,
      cellProvider=dataSourceCellProvider,
    )

    # 初期データを読み込みます
    snapshot = self.initialSnapshot()

    self.dataSource.applySnapshot(
      snapshot,
      toSection=Section.main,
      animatingDifferences=False,
    )
    '''
    self.dataSource.applySnapshot(
      snapshot,
      animatingDifferences=False,
    )
    '''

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
    snapshot = NSDiffableDataSourceSectionSnapshot.new()

    #snapshot = NSDiffableDataSourceSnapshot.new()

    def addItems_toParent_(
      menuItems: list[OutlineItem],
      parent: OutlineItem | None,
    ) -> None:
      snapshot.appendItems_intoParentItem_(menuItems, parent)
      for menuItem in menuItems:
        if menuItem.subitems is not None:
          addItems_toParent_(menuItem.subitems, menuItem)

    addItems_toParent_(self.menuItems, None)
    '''
    snapshot.appendSectionsWithIdentifiers_([Section.main])
    snapshot.appendItemsWithIdentifiers(
      self.menuItems,
      intoSectionWithIdentifier=Section.main,
    )
    '''
    return snapshot

  # MARK: - UICollectionViewDelegate
  @objc_method
  def splitViewWantsToShowDetail(self) -> bool:
    if (splitViewController := self.splitViewController) is not None:
      return splitViewController.traitCollection.horizontalSizeClass == UIUserInterfaceSizeClass.regular
    else:
      return False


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
