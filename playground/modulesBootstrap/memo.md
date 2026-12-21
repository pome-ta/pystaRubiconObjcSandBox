# 📝 2026/12/22

## 引っ越しも終えたし、こっちでオーディオでもやろうかなぁ



# 📝 2026/12/12

## 引越し準備

そろそろ、仮であるここから、実際リポジトリへの移行を考える

### メイン側

- ブランチがたくさんあるから、整理したい
  - 古いのどうしよ、確認するか？
- いまのmain を`stable` として、タグでも切っておきたい
- 呼び方が違うやつを事前に整理しておきたい

### こちら

- item 処理とかまではやるか？
- main 側の呼ぶやつを入れておきたい？

## ドキュメント的な整理

結構、前処理というか、準備することが多いかもな。。。
アドカレとして考えると分配考えてもいいかもなぁ

- `objc_frameworks` のコピペのかたまり。。。
- bootstrap
- そもそもmodules のやつ
- catalog のutil


### `objc_frameworks/` の`IntEnum` と`IntFlag`


極論、`IntEnum` 一辺倒でも問題はない、、、

`IntFlag` だとビット演算した後でも型は残る（`IntEnum` は`int` 型に戻る）。
`IntFlag` だと2の累乗を割り当てるのが基本。

`1 << 0` の表記や、処理として明らかにビット演算の時には`IntFlag` にしてみる。くらいの感覚にするか。






# 📝 2026/12/11

## Block 処理

### 引数型アノテーション

- `objc_id`
  - 違う: `ObjCInstance`
    - 内部で`objc_id` に勝手に変換される
- プリミティブな型

`objc_id` は、ポインタとしてやってくる。
引数宣言で、`{{obj}}_ptr: objc_id` としてあげて、メソッド内で`{{obj}} = ObjCInstance({{obj}}_ptr)` と、ラップして使用。

### 返り値型アノテーション

- 無しなら :`None`
- `objc_id`
  - `return` : `{{obj}}.ptr.value`
    - オブジェクトポインタを返したい
    - `@objc_method` では、ラップを自動処理。Block では書く

### デコレーター`@Block`

渡す先の引数として、`Block` を期待している場合はデコレーター不要。
ただし、`Block` メソッド定義先では、型アノテーションを明記する。

## `.registerClass_forCellReuseIdentifier` みたいなやつ

`UITableView` と違い`UICollectionView` では、使用しない。

`UICollectionViewDiffableDataSource` 生成時処理で、自動登録されるとか。

### 弱参照

Swift をObjective-C へ読み替えた時に、`__weak typeof(self) weakSelf = self;` こんなのが出た。

[rubicon-objc : 弱い参照 | DeepWiki](https://deepwiki.com/search/9c5b999c-b04c-46ab-9ab4-a16f33f9d082)

> Rubicon-objc では、Objective-C の `__weak` 構文は存在しないので、Python 側の `weakref` を使います。`ObjCInstance` は `weakref` 対応です(内部キャッシュが `WeakValueDictionary` なので)

## 避難

<details>

<summary>`outlineViewController.py` 簡略版</summary>

```python
if __name__ == '__main__':
  try:  # bootstrap for boilerplate to configure local modules
    import bootstrap  # noqa: F401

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

    #@Block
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
      cell.contentConfiguration = contentConfiguration

    cellRegistration = UICollectionViewCellRegistration.registrationWithCellClass(
      UICollectionViewListCell,
      configurationHandler=cellRegistrationHandler,
    )

    #@Block
    def dataSourceCellProvider(
      collectionView_ptr: objc_id,
      indexPath_ptr: objc_id,
      item_ptr: objc_id,
    ) -> objc_id:

      collectionView = ObjCInstance(collectionView_ptr)
      indexPath = ObjCInstance(indexPath_ptr)
      item = ObjCInstance(item_ptr)

      cell = collectionView.dequeueConfiguredReusableCellWithRegistration(
        cellRegistration,
        forIndexPath=indexPath,
        item=item,
      )

      return cell.ptr.value

    self.dataSource = UICollectionViewDiffableDataSource.alloc(
    ).initWithCollectionView(
      self.outlineCollectionView,
      cellProvider=dataSourceCellProvider,
    )

    snapshot = self.initialSnapshot()
    self.dataSource.applySnapshot(
      snapshot,
      animatingDifferences=False,
    )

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

    snapshot = NSDiffableDataSourceSnapshot.new()
    section_main = at('main')

    snapshot.appendSectionsWithIdentifiers_(at([section_main]))
    snapshot.appendItemsWithIdentifiers(
      self.menuItems,
      intoSectionWithIdentifier=section_main,
    )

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


```

</details>

## そろそろ、、、

リポジトリ移動してやるかなぁ、、、
その前に整理するか、、、

# 📝 2026/12/07

まるっと内容変わるので、同日だけど切り分け

## `UICollectionView`、`UICollectionViewDiffableDataSource` の rubicon(objc) 実装

[pystaUIKitCatalogChallenge/memo.md at fb76d557bf66505cc5ad5db2cb7e890fdf5fd06e · pome-ta/pystaUIKitCatalogChallenge · GitHub](https://github.com/pome-ta/pystaUIKitCatalogChallenge/blob/fb76d557bf66505cc5ad5db2cb7e890fdf5fd06e/memo.md?plain=1#L682)

### とりま、情報収集

- [UICollectionView | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionview?language=objc)
- [UICollectionViewDiffableDataSource | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdiffabledatasourcereference?language=objc)
- [NSDiffableDataSourceSnapshot | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/nsdiffabledatasourcesnapshotreference?language=objc)
- [UICollectionViewDelegate | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdelegate)

- [UICollectionLayoutListConfiguration | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionlayoutlistconfiguration-c.class?language=objc)
- [UICollectionViewCompositionalLayout | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewcompositionallayout?language=objc)
  - [layoutWithListConfiguration: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewcompositionallayout/layoutwithlistconfiguration:?language=objc)
- [UICollectionViewCellRegistration | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewcellregistration)
  - [registrationWithCellClass:configurationHandler: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewcellregistration/registrationwithcellclass:configurationhandler:)
  - [UICollectionViewListCell | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewlistcell?language=objc)
    - [defaultContentConfiguration | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewlistcell/defaultcontentconfiguration?language=objc)
- [UICollectionViewDiffableDataSource(Reference) | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdiffabledatasourcereference?language=objc)
  - [initWithCollectionView:cellProvider: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdiffabledatasourcereference/init%28collectionview:cellprovider:%29?language=objc)
  - [dequeueConfiguredReusableCellWithRegistration:forIndexPath:item: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionview/dequeueconfiguredreusablecellwithregistration:forindexpath:item:?changes=_3&language=objc)
  - [applySnapshot:toSection:animatingDifferences: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdiffabledatasourcereference/applysnapshot%28_%3AtoSection:animatingDifferences:%29?language=objc)
- [NSDiffableDataSourceSectionSnapshot(Reference) | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/nsdiffabledatasourcesectionsnapshotreference?language=objc)
  - [appendItems:intoParentItem: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/nsdiffabledatasourcesectionsnapshotreference/appenditems%28_%3Aintoparentitem:%29?language=objc)

- ([applySnapshot:animatingDifferences: | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uicollectionviewdiffabledatasourcereference/applysnapshot%28_%3Aanimatingdifferences:%29?language=objc))

# 📝 2026/12/07

## extension

extension 処理。さてこれがいけるかな、、、？

```python: rbedge/extension.py
from collections.abc import Callable  # use in Annotations
from typing import TypeVar  # use in Annotations

from pyrubicon.objc import ObjCClass  # api

__all__: list[str] = [
  'add_extension',
  'register_methods',
]

T = TypeVar('T', bound=ObjCClass)


def register_methods(extension_class: type, objc_class: ObjCClass) -> None:
  for attr_name, obj in vars(extension_class).items():
    if hasattr(obj, 'class_register'):
      obj.class_register(objc_class, attr_name)


def add_extension(extension_class: type) -> Callable[[T], T]:

  def decorator(objc_class: T) -> T:
    register_methods(extension_class, objc_class)
    return objc_class

  return decorator


```

## title 判断

```python
print(self.navigationItem.objc_class._cache_property_mutator('title'))
```

super ではなく、インスタンス生成後の代入か？みたいな視点では面倒かなー

本気でやりたいなら、`navigationItemTitle` 属性みたいなのを生やして、明確に分岐させるとか、、、？

## `BaseTableViewController` の`centeredHeaderView`

始めるとしますか、、、

（free の）ChatGPT とGemini でそれぞれ違うこと言ってやがる、、、

全然問題なく実装終えたわ。返り値の型を過去に勘違いして`objc_id` としてたから、モヤモヤしてたっぽいな。

# 📝 2026/12/06

## class `CaseElement`

`.configHandler` として、インスタンスメソッドを持たせようとしたけど、ダメっぽい。

```python
class CaseElement(NSObject):


  title: ObjCInstance | NSString | str = objc_property()
  cellID: ObjCInstance | NSString | str = objc_property()
  configHandler = objc_property(object, weak=True)

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t\t- {NSStringFromClass(__class__)}: dealloc')
    pass


  @objc_method
  def initWithTitle_cellID_configHandler_(
    self,
    title,
    cellID,
    configHandler: object,
  ) -> ObjCInstance:
    self = ObjCInstance(send_super(
      __class__,
      self,
      'init',
      restype=objc_id,
    ))

    if self is None:
      return

    self.title = title
    self.cellID = cellID
    self.configHandler = configHandler

    return self

  @objc_method
  def targetView_(self, cell) -> ObjCInstance:
    return cell.contentView.subviews()[0] if cell is not None else None

```

`weak=True` しないと落ちるし、通っても無反応

```python
    self.testCells.addObjectsFromArray_([
      CaseElement.alloc().initWithTitle(
        localizedString('AddContactTitle'),
        cellID=ButtonKind.buttonSystemAddContact.value,
        configHandler=self.configureSystemContactAddButton_,
      ),
    ]
```

これが、できない。Block の案もあったけど、面倒かなぁと。

# 📝 2026/12/05

## つづき（`BaseTableViewController(UITableViewController)` について考える）

[run check · pome-ta/pystaRubiconObjcSandBox@4907767 · GitHub](https://github.com/pome-ta/pystaRubiconObjcSandBox/commit/490776773ca9818bc2d81ad06787aa695f286ca8)

`centeredHeaderView` は、使わず素で出す。

`buttonViewController.py` で:

```python
    self.testCells.addObjectsFromArray_([
      CaseElement.alloc().initWithTitle(
        localizedString('AddContactTitle'),
        cellID=ButtonKind.buttonSystemAddContact.value,
        configHandlerName='configureSystemContactAddButton:',
      ),
      CaseElement.alloc().initWithTitle(
        localizedString('DetailDisclosureTitle'),
        cellID=ButtonKind.buttonDetailDisclosure.value,
        configHandlerName='configureSystemDetailDisclosureButton:',
      ),
      CaseElement.alloc().initWithTitle(
        localizedString('GrayTitle'),
        cellID=ButtonKind.buttonStyleGray.value,
        configHandlerName='configureStyleGrayButton:',
      ),
    ])

```

で、出す。

```python
    [
      self.tableView.registerClass(
        prototype['cellClass'],
        forCellReuseIdentifier=prototype['identifier'],
      ) for prototype in test_prototypes
    ]
```

を、`init` あたりで呼んでしまってるから、要調整。
ここでは、その時のpush のURL を指定してるので、直すのが面倒なのでそのままにしちゃいます。

### 事前準備

モジュールとしての事前準備

- [py_utils/add_prototype_decorator.py](https://github.com/pome-ta/pystaRubiconObjcSandBox/blob/490776773ca9818bc2d81ad06787aa695f286ca8/playground/modulesBootstrap/app/py_utils/add_prototype_decorator.py)
- [py_utils/localizableStrings.py](https://github.com/pome-ta/pystaRubiconObjcSandBox/blob/490776773ca9818bc2d81ad06787aa695f286ca8/playground/modulesBootstrap/app/py_utils/localizableStrings.py)
- [py_utils/project_paths.py](https://github.com/pome-ta/pystaRubiconObjcSandBox/blob/490776773ca9818bc2d81ad06787aa695f286ca8/playground/modulesBootstrap/app/py_utils/project_paths.py)
- [py_utils/storyboard_prototype.py](https://github.com/pome-ta/pystaRubiconObjcSandBox/blob/490776773ca9818bc2d81ad06787aa695f286ca8/playground/modulesBootstrap/app/py_utils/storyboard_prototype.py)

継承させて実行

- [controls/button/buttonViewController.py](https://github.com/pome-ta/pystaRubiconObjcSandBox/blob/490776773ca9818bc2d81ad06787aa695f286ca8/playground/modulesBootstrap/app/controls/button/buttonViewController.py)

いまのところキモい所はないが、`CaseElement` の、`configHandlerName` の呼び方が次の山場か？

### ディレクトリ階層整理

```
.app
├── __main__.py
├── application
│   ├── __init__.py
│   ├── baseTableViewController.py
│   └── caseElement.py
├── controls
│   └── button
│       ├── buttonViewController.py
│       ├── storyboard_buttonViewController.py
│       └── test_storyboard_buttonViewController.py
├── main_app.py
└── py_utils
    ├── add_prototype_decorator.py
    ├── localizableStrings.py
    ├── project_paths.py
    └── storyboard_prototype.py
```

## まずは、`configHandlerName` の処理かな

`centeredHeaderView` は一旦ペンディング。

ボタンが押された時の処理のおさらい

### `baseTableViewController.py` 側

```python
  @objc_method
  def tableView_cellForRowAtIndexPath_(self, tableView,
                                       indexPath) -> ObjCInstance:

    cellTest = self.testCells[indexPath.section]
    cell = tableView.dequeueReusableCellWithIdentifier_forIndexPath_(
      cellTest.cellID, indexPath)

    if (view := cellTest.targetView(cell)):
      configHandlerName = str(cellTest.configHandlerName)

      self.performSelector_withObject_(SEL(configHandlerName), view)

    return cell
```

```py
    if (view := cellTest.targetView(cell)):
      configHandlerName = str(cellTest.configHandlerName)

      self.performSelector_withObject_(SEL(configHandlerName), view)
```

ここについて、

```python
# ハンドラが void（戻り値なし）の場合 — 設定系メソッドならたぶんこれ
send_message(self, SEL(configHandlerName), view, restype=None, argtypes=[objc_id])

# ハンドラが id を返す場合
send_message(self, SEL(configHandlerName), view, restype=objc_id, argtypes=[objc_id])
```

これを試すか？

`CaseElement` 内で、`SEL` を持たせるようにするか？
メソッドとして、`.configHandler_` を持たせて`view` を読ませる？

`CaseElement` で、そもそも持っている`view` を出して、変数として得てまた渡すのか？
Gemini くんは、

```objc
// BaseTableViewController.m の tableView:cellForRowAtIndexPath: 内イメージ
UIView *target = [element targetView:cell];
if (target != nil && [self respondsToSelector:element.configSelector]) {
    IMP imp = [self methodForSelector:element.configSelector];
    void (*func)(id, SEL, UIView *) = (void *)imp;
    func(self, element.configSelector, target);
}
```

と、セレクタを作るらしい。。。

# 📝 2026/12/04

## `BaseTableViewController(UITableViewController)` について考える

- UITableViewController の理解
  - [UITableViewController | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uitableviewcontroller?language=objc)
- `tableView_cellForRowAtIndexPath_` 内
  - `self.performSelector_withObject_(SEL(configHandlerName), view)`
  - 再検討

## `objc_frameworks/` まわり

`__init__.py` 更新だるいから、`*` か？
となると、いよいよどこになにがあるかわからんくなる？

```py
__all__: list[str] = [
  ,
]
```

一旦ペンディングしておくか

## `__main__.py` は、、、

`-m` 実行は、import パスの確認でもあるのだけど、`-m __main__` が怒られるから、`main_app.py` を用意。

慣例的に`__main__.py` では、`if __name__ == '__main__':` を使わないらしい。

## ファイルごとのimport の書き方

単体実行中を想定してない場合（概ね、ボイラープレートが無い）と、対象import ファイルが近い場合は、`.` でimport

と、いまはしておく

# 📝 2026/12/03

## `objc_frameworks/` で探すやつ

現状は、`UIKit` のみ、今後必要に応じて追記（探す）

### UIKit

[objc2_ui_kit - Rust](https://docs.rs/objc2-ui-kit/latest/objc2_ui_kit/)

バージョン固定どうしようかなぁ

# 📝 2026/12/02

## `UIKitCatalogCreatingAndCustomizingViewsAndControls/` のpath 持ってていいよな？

[pystaUIKitCatalogChallenge/customToolbarViewController.py at fb76d557bf66505cc5ad5db2cb7e890fdf5fd06e · pome-ta/pystaUIKitCatalogChallenge · GitHub](https://github.com/pome-ta/pystaUIKitCatalogChallenge/blob/fb76d557bf66505cc5ad5db2cb7e890fdf5fd06e/customToolbarViewController.py#L92)

こんな感じで、参照するのだもんね、、、

```python
    image_path = f'./UIKitCatalogCreatingAndCustomizingViewsAndControls/UIKitCatalog/Assets.xcassets/toolbar_background.imageset/toolbar_background_{scale}x.png'
```

# 📝 2026/12/01

## `BaseTableViewController` 挙動

テストしておきたい

でも、結局継承するもんな

### それまでに

```
app
├── __main__.py
├── application
│   ├── __init__.py
│   ├── baseTableViewController.py
│   └── caseElement.py
├── controls
│   └── button
│       ├── buttonViewController.py
│       ├── storyboard_buttonViewController.py
│       └── test_storyboard_buttonViewController.py
└── py_utils
    ├── add_prototype_decorator.py
    ├── localizableStrings.py
    └── storyboard_prototype.py


```

`buttonViewController.py` でテストするか。

その後に、`ButtonViewController+Configs.swift` を分割できるか考えよう

# 📝 2026/11/30

## モジュールのimport path

直接実行しない箇所は、`.` で呼ぶか？
ボイラープレート呼ぶと`.` で呼べないため。また、`pyrubicon` が呼べてない状況。

### そもそもimport の書き方、、、

`.` って、そのディレクトリ名を省略しているだけ。
ボイラープレートで、path の追加をしている。

`app.controls.button.test_storyboard_buttonViewController`

`try` で、`ImportError` 取り回ししてみけるけど、必須で書くことは忘れそう

## タイトルのサイズ

test のになると、class 名がアホほど長くなり、実行インデックスの把握が難しくなりそう。

title 部分を調整しようとしたけど、設定書くの面倒なのでペンディング（今後実装でやるの、、、）

## 今までのも、まとめておかないと忘れる、、、

ざっと書く

- ボイラープレートとして、local modules をimport できる仕組み
  - `bootstrap.py` で処理
  - `-m` での実行や（主に）Pythonista3 の直接実行でも参照できるように
  - pip を使わない前提
  - ディレクトリ階層関係で、参照したいものが、兄弟ディレクトリ（の上階層）に出てくるため
  - 大きなモノレポ的なイメージ
- `from (py)rubicon.objc import ~` を基本（ドキュメントに則る）とする
  - 何から持ってきてるか曖昧になるため`# api` と参照先をメモ
  - 参照先ごとに行は分けている
- `app` としてるが、今後（本番移行）では、`catalogApp` とかかな？
- xcode で振り分けられるディレクトリ階層としている
  - 単純フォルダやリポジトリのtree では、フラットとなる
- Python 都合な処理は、`py_utils` ディレクトリ内に書く
- storyboard 構築のものは、`storyboard_~.py` とし確認用（テスト）として、`test_storyboard_~.py` にて検証。
  - `storyboard_~.py` 内は、一つ一つ構成として準備する感じ
  - 構成物を`prototypes` へ配列として格納
- 深い理由はないが`__all__: list[str] = []` で、出口を制限

## 一旦`UITableViewController` の挙動思い出す

なんか、返り値で面倒だった記憶あるので、

# 📝 2026/11/29

https://developer.apple.com/documentation/uikit/uikit-catalog-creating-and-customizing-views-and-controls?language=objc
[UIKit Catalog: Creating and customizing views and controls | Apple Developer Documentation](https://developer.apple.com/documentation/uikit/uikit-catalog-creating-and-customizing-views-and-controls?language=objc)

[ja | UIKit Catalog: Creating and customizing views and controls | Apple Developer Documentation](https://developer.apple.com/jp/documentation/uikit/uikit-catalog-creating-and-customizing-views-and-controls?language=objc)
https://developer.apple.com/jp/documentation/uikit/uikit-catalog-creating-and-customizing-views-and-controls?language=objc

storyboard は多分、、おけ、、、

`BaseTableViewController` か、、、

## ディレクトリ

```
UIKitCatalog
├── README.md
│
├── UIKitCatalog
│   ├── UIKitCatalog.entitlements
│   │
│   ├── Application
│   │   ├── AppDelegate.swift
│   │   ├── SceneDelegate.swift
│   │   ├── OutlineViewController.swift
│   │   ├── CaseElement.swift
│   │   └── BaseTableViewController.swift
│   │
│   ├── Controls
│   │   ├── Button
│   │   │   ├── ButtonViewController.swift
│   │   │   ├── ButtonViewController+Configs.swift
│   │   │   └── ButtonViewController.storyboard
│   │   │
│   │   ├── Menu Button
│   │   │   ├── MenuButtonViewController.swift
│   │   │   └── MenuButtonViewController.storyboard
│   │   │
│   │   ├── Pointer Interaction Button
│   │   │   ├── PointerInteractionButtonViewController.swift
│   │   │   └── PointerInteractionButtonViewController.storyboard
│   │   │
│   │   ├── Page Control
│   │   │   ├── DefaultPageControlViewController.swift
│   │   │   ├── CustomPageControlViewController.swift
│   │   │   ├── CustomPageControlViewController.storyboard
│   │   │   └── DefaultPageControlViewController.storyboard
│   │   │
│   │   ├── Search
│   │   │   ├── DefaultSearchBarViewController.swift
│   │   │   ├── CustomSearchBarViewController.swift
│   │   │   ├── CustomSearchBarViewController.storyboard
│   │   │   └── DefaultSearchBarViewController.storyboard
│   │   │
│   │   ├── Segmented
│   │   │   ├── SegmentedControlViewController.swift
│   │   │   └── SegmentedControlViewController.storyboard
│   │   │
│   │   ├── Slider
│   │   │   ├── SliderViewController.swift
│   │   │   └── SliderViewController.storyboard
│   │   │
│   │   ├── Stepper
│   │   │   ├── StepperViewController.swift
│   │   │   └── StepperViewController.storyboard
│   │   │
│   │   ├── Switch
│   │   │   ├── SwitchViewController.swift
│   │   │   └── SwitchViewController.storyboard
│   │   │
│   │   └── TextField
│   │       ├── TextFieldViewController.swift
│   │       └── TextFieldViewController.storyboard
│   │
│   ├── Views
│   │   ├── ActivityIndicator
│   │   │   ├── ActivityIndicatorViewController.swift
│   │   │   └── ActivityIndicatorViewController.storyboard
│   │   │
│   │   ├── AlertControllerViewController.swift
│   │   ├── AlertControllerViewController.storyboard
│   │   ├── TextViewController.swift
│   │   ├── TextViewController.storyboard
│   │   │
│   │   ├── Image View
│   │   │   ├── ImageViewController.swift
│   │   │   ├── ImageViewController.storyboard
│   │   │   ├── SymbolViewController.swift
│   │   │   └── SymbolViewController.storyboard
│   │   │
│   │   ├── ProgressView
│   │   │   ├── ProgressViewController.swift
│   │   │   └── ProgressViewController.storyboard
│   │   │
│   │   ├── StackViewController.swift
│   │   ├── StackViewController.storyboard
│   │   │
│   │   ├── Toolbar
│   │   │   ├── DefaultToolbarViewController.swift
│   │   │   ├── TintedToolbarViewController.swift
│   │   │   ├── CustomToolbarViewController.swift
│   │   │   ├── CustomToolbarViewController.storyboard
│   │   │   ├── DefaultToolbarViewController.storyboard
│   │   │   └── TintedToolbarViewController.storyboard
│   │   │
│   │   ├── VisualEffectViewController.swift
│   │   ├── VisualEffectViewController.storyboard
│   │   ├── WebViewController.swift
│   │   └── WebViewController.storyboard
│   │
│   ├── Pickers
│   │   ├── DatePickerController.swift
│   │   ├── DatePickerController.storyboard
│   │   ├── PickerViewController.swift
│   │   ├── PickerViewController.storyboard
│   │   ├── ColorPickerViewController.swift
│   │   ├── ColorPickerViewController.storyboard
│   │   ├── FontPickerViewController.swift
│   │   ├── FontPickerViewController.storyboard
│   │   ├── ImagePickerViewController.swift
│   │   └── ImagePickerViewController.storyboard
│   │
│   ├── Assets.xcassets
│   │
│   └── Supporting Files
│       ├── UIKitCatalog-Info.plist
│       ├── Main.storyboard
│       ├── LaunchScreen.storyboard
│       ├── content.html
│       ├── InfoPlist.strings
│       ├── Localizable.strings
│       ├── Localizable.stringsdict
│       └── Credits.rtf
│
├── Products
│   └── UIKitCatalog.app
│
├── Frameworks
│   └── WebKit.framework
│
├── Configuration
│   └── SampleCode.xcconfig
│
└── LICENSE
    └── LICENSE.txt
```

# 📝 2026/11/28

## catalog やる

まずは、storyboard かな？

`init~` 処理など丁寧にやっていきたい。

`/objc_frameworks/UIKit/__init__.py` とかの、参照とかってこれでいいんかな？
中身は、`.hoge` として呼んでるけど、、、

## いつも忘れる

Pythonista3 改行させない

```python
# yapf: disable
# yapf: enable
```

1行なら、`disable` だけでも

でも使わないかも

# 📝 2026/11/27

## プロジェクト内module の取得

一旦これで着地かな？

### 概要というか、意図というか、、、

- `bootstrap.py` をtop ディレクトリに置く
- コード実行時、真っ先に読み込ませる

全体的に:

- inspector に無駄な情報を出したくない
  - 「無駄」とは、bootstrap を使いローカルmodule をimport できるようにする処理の形跡のこと
- 実行ファイル側のボイラープレートをできるだけ簡素にする
  - 何をしてるのか？は、判断できる程度に

### コード

#### `./bootstrap.py`

```python
# 当ファイルを起点にlocal modules のpath を通す
from pathlib import Path as _Path
import sys as _sys

__all__: list[str] = [
  '_setup',
]

_SRC_DIR_NAME = 'app'  # todo: 要書き換え(project 構成に依る)
_MODULES_DIR_NAME = 'pystaRubiconModules'

# 上に書いたディレクトリほど import 探索の優先度が高くなる
SEARCH_DIRS = (
  _SRC_DIR_NAME,  # 1. 作業用トップディレクトリ(最優先)
  _MODULES_DIR_NAME,  # 2. 共通ローカルモジュール群
)
ROOT_DIR = _Path(__file__).resolve().parent


def _setup(root_dir: _Path = ROOT_DIR) -> None:
  _target_paths = []
  for dir_name in SEARCH_DIRS:
    if not (dir_path := root_dir / dir_name).is_dir():
      raise FileNotFoundError(f'Directory not found: {dir_path}')
    _target_paths.append(str(dir_path))

  target_set = set(_target_paths)
  _sys.path[:] = [
    *_target_paths,
    *(p for p in _sys.path if p not in target_set),
  ]


_setup()

```

#### 実行したいファイルの先頭

```python
# `bootstrap.py` ファイルを`bootstrap` としてimport したい場合
if __name__ == '__main__':
  try:  # bootstrap for boilerplate to configure local modules
    import bootstrap  # noqa: F401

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
```

# 📝 2026/11/09

いや、root ディレクトリに`bootstrap.py` は、意味なさすぎ？
わざわざトップに顔を出す必要あるか？

a-shell で、`python -m app` 実行すると、親ディレクトリを拾う。

```
hoge
file_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/app/__main__.py
hoge_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/bootstrap.py

sys.path:
---
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python313.zip
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13/lib-dynload
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13/site-packages

```

```
hoge
file_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/app/__main__.py
hoge_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/bootstrap.py

sys.path:
---
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/app
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python313.zip
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13/lib-dynload
---
/private/var/containers/Bundle/Application//a-Shell-mini.app/Library/lib/python3.13/site-packages

```

```
hoge
file_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/app/__main__.py
hoge_path:
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/bootstrap.py

sys.path:
---
/private/var/mobile/Containers/Shared/AppGroup//File Provider Storage/Repositories/pystaRubiconObjcSandBox/playground/modulesBootstrap/app
---
/private/var/mobile/Containers/Shared/AppGroup//Pythonista3/Documents/site-packages-3
---
/private/var/mobile/Containers/Shared/AppGroup//Pythonista3/Documents/site-packages
---
/var/containers/Bundle/Application//Pythonista3.app/Frameworks/Py3Kit.framework/pylib
---
/var/containers/Bundle/Application//Pythonista3.app/Frameworks/Py3Kit.framework/pylib/site-packages
---
/var/containers/Bundle/Application//Pythonista3.app/Frameworks/Py3Kit.framework/pylib/site-packages/pythonista
---
/var/containers/Bundle/Application//Pythonista3.app/Frameworks/Py3Kit.framework/pylib/site-packages/PIL_compat


```

# 📝 2026/11/08

`bootstrap.py` から、module をいい感じに取り回す。

今までは、`playground` としていだが、`app` ？`src` ？

UIKitCatalog なら、`catalog` とかにするかな？
