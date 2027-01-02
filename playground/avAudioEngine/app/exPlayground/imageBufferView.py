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
from math import sin, tau
from random import uniform
from collections.abc import Callable  # use in Annotations

import weakref

from pyrubicon.objc import (
  NSObject,
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
)  # api
from pyrubicon.objc import (
  send_super,
  objc_id,
  SEL,
)  # runtime
from pyrubicon.objc import CGRect, CGFloat  # types
from pyrubicon.objc.api import NSData
from pyrubicon.objc.types import with_preferred_encoding

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit import (
  UIControlEvents,  # .UIControl
  UILayoutConstraintAxis,  # .UIView
  UIStackViewAlignment,  # .UIStackView
  UIViewAutoresizing,  # .UIView
)

from objc_frameworks.CoreGraphics.constants import framework as CoreGraphics
# from objc_frameworks.QuartzCore.constants import framework as QuartzCore
from objc_frameworks.QuartzCore.constants import _get_const

from rbedge import pdbr

__all__: list[str] = [
  'main',
]

# --- ViewController
UIViewController = ObjCClass('UIViewController')
NSLayoutConstraint = ObjCClass('NSLayoutConstraint')
UIColor = ObjCClass('UIColor')
UIImageView = ObjCClass('UIImageView')
UIView = ObjCClass('UIView')

UIGraphicsImageRenderer = ObjCClass('UIGraphicsImageRenderer')
#UIGraphicsRendererFormat = ObjCClass('UIGraphicsRendererFormat')
#UIGraphicsImageRendererContext = ObjCClass('UIGraphicsImageRendererContext')


class ReleaseChecker(NSObject):
  """
  確認用: rubicon-objc で参照が解決され`dealloc` まで走るか
  """

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t\t\t- {NSStringFromClass(__class__)}: dealloc')
    pass

  @objc_method
  def init(self) -> ObjCInstance:
    self = ObjCInstance(send_super(
      __class__,
      self,
      'init',
      restype=objc_id,
    ))
    #print(f'\t\t{NSStringFromClass(__class__)}: init')
    if self is None:
      return

    return self


class TapBufferMeta(type):

  @property
  def size(cls) -> int:
    return int(cls.width * cls.height)

  @size.setter
  def size(cls, width_height: tuple[int, int]) -> None:
    width, height = width_height
    cls.width = width
    cls.height = height


class TapBufferState(metaclass=TapBufferMeta):

  width: int = 64
  height: int = 16


from enum import IntEnum


class CGImageComponentInfo(IntEnum):
  # ref: [CGImage.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGImage.rs.html#68-73)
  # xxx: Python と衝突？
  #[doc(alias = "kCGImageComponentInteger")]
  integer = 0 << 8
  #[doc(alias = "kCGImageComponentFloat")]
  float = 1 << 8


class CGImageByteOrderInfo(IntEnum):
  # ref: [CGImage.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGImage.rs.html#90-104)
  #[doc(alias = "kCGImageByteOrderMask")]
  #[deprecated]
  orderMask = 0x7000
  #[doc(alias = "kCGImageByteOrderDefault")]
  orderDefault = 0 << 12
  #[doc(alias = "kCGImageByteOrder16Little")]
  order16Little = 1 << 12
  #[doc(alias = "kCGImageByteOrder32Little")]
  order32Little = 2 << 12
  #[doc(alias = "kCGImageByteOrder16Big")]
  order16Big = 3 << 12
  #[doc(alias = "kCGImageByteOrder32Big")]
  order32Big = 4 << 12


class CGBitmapInfo(IntEnum):
  # ref: [CGImage.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGImage.rs.html#152-187)
  #[doc(alias = "kCGBitmapAlphaInfoMask")]
  alphaInfoMask = 0x1F
  #[doc(alias = "kCGBitmapComponentInfoMask")]
  componentInfoMask = 0xF00
  #[doc(alias = "kCGBitmapByteOrderInfoMask")]
  byteOrderInfoMask = 0x7000
  #[doc(alias = "kCGBitmapPixelFormatInfoMask")]
  pixelFormatInfoMask = 0xF0000
  #[doc(alias = "kCGBitmapFloatInfoMask")]
  #[deprecated]
  #floatInfoMask = CGBitmapInfo::ComponentInfoMask.0
  floatInfoMask = componentInfoMask
  #[doc(alias = "kCGBitmapByteOrderMask")]
  #[deprecated]
  #byteOrderMask = CGBitmapInfo::ByteOrderInfoMask.0
  byteOrderMask = byteOrderInfoMask
  #[doc(alias = "kCGBitmapFloatComponents")]
  #[deprecated]
  #floatComponents = CGImageComponentInfo::Float.0
  floatComponents = CGImageComponentInfo.float
  #[doc(alias = "kCGBitmapByteOrderDefault")]
  #[deprecated]
  #byteOrderDefault = CGImageByteOrderInfo::OrderDefault.0
  byteOrderDefault = CGImageByteOrderInfo.orderDefault
  #[doc(alias = "kCGBitmapByteOrder16Little")]
  #[deprecated]
  #byteOrder16Little = CGImageByteOrderInfo::Order16Little.0
  byteOrder16Little = CGImageByteOrderInfo.order16Little
  #[doc(alias = "kCGBitmapByteOrder32Little")]
  #[deprecated]
  #byteOrder32Little = CGImageByteOrderInfo::Order32Little.0
  byteOrder32Little = CGImageByteOrderInfo.order32Little
  #[doc(alias = "kCGBitmapByteOrder16Big")]
  #[deprecated]
  #byteOrder16Big = CGImageByteOrderInfo::Order16Big.0
  byteOrder16Big = CGImageByteOrderInfo.order16Big
  #[doc(alias = "kCGBitmapByteOrder32Big")]
  #[deprecated]
  #byteOrder32Big = CGImageByteOrderInfo::Order32Big.0
  byteOrder32Big = CGImageByteOrderInfo.order32Big


class CGImageAlphaInfo(IntEnum):
  # ref: [CGImage.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGImage.rs.html#34-51)
  #[doc(alias = "kCGImageAlphaNone")]
  none = 0
  #[doc(alias = "kCGImageAlphaPremultipliedLast")]
  premultipliedLast = 1
  #[doc(alias = "kCGImageAlphaPremultipliedFirst")]
  premultipliedFirst = 2
  #[doc(alias = "kCGImageAlphaLast")]
  last = 3
  #[doc(alias = "kCGImageAlphaFirst")]
  first = 4
  #[doc(alias = "kCGImageAlphaNoneSkipLast")]
  noneSkipLast = 5
  #[doc(alias = "kCGImageAlphaNoneSkipFirst")]
  noneSkipFirst = 6
  #[doc(alias = "kCGImageAlphaOnly")]
  only = 7


class CGColorRenderingIntent(IntEnum):
  # ref: [CGColorSpace.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGColorSpace.rs.html#34-45)

  #[doc(alias = "kCGRenderingIntentDefault")]
  renderingIntentDefault = 0
  #[doc(alias = "kCGRenderingIntentAbsoluteColorimetric")]
  renderingIntentAbsoluteColorimetric = 1
  #[doc(alias = "kCGRenderingIntentRelativeColorimetric")]
  renderingIntentRelativeColorimetric = 2
  #[doc(alias = "kCGRenderingIntentPerceptual")]
  renderingIntentPerceptual = 3
  #[doc(alias = "kCGRenderingIntentSaturation")]
  renderingIntentSaturation = 4


CGDataProviderRef = objc_id
# ref: [CGDataProvider.rs - source](https://docs.rs/objc2-core-graphics/latest/src/objc2_core_graphics/generated/CGDataProvider.rs.html#179-180)
CGDataProviderReleaseDataCallback = ctypes.CFUNCTYPE(
  None,
  ctypes.c_void_p,
  ctypes.c_void_p,
  ctypes.c_size_t,
)


def CGDataProviderCreateWithData(
  info: ctypes.c_void_p,
  data: ctypes.c_void_p,
  size: ctypes.c_size_t,
  releaseData: CGDataProviderReleaseDataCallback,
) -> CGDataProviderRef:
  try:
    _func = CGDataProviderCreateWithData._cfunc
  except AttributeError:
    _func = CoreGraphics.CGDataProviderCreateWithData
    _func.restype = CGDataProviderRef
    _func.argtypes = [
      ctypes.c_void_p,
      ctypes.c_void_p,
      ctypes.c_size_t,
      CGDataProviderReleaseDataCallback,
    ]
    CGDataProviderCreateWithData._cfunc = _func

  return _func(info, data, size, releaseData)


def CGDataProviderCreateWithCFData(data: objc_id) -> CGDataProviderRef:
  try:
    _func = CGDataProviderCreateWithCFData._cfunc
  except AttributeError:
    _func = CoreGraphics.CGDataProviderCreateWithCFData
    _func.restype = CGDataProviderRef
    _func.argtypes = [
      objc_id,
    ]
    CGDataProviderCreateWithCFData._cfunc = _func

  return _func(data)


def CGDataProviderRelease(provider: CGDataProviderRef) -> None:
  try:
    _func = CGDataProviderRelease._cfunc
  except AttributeError:
    _func = CoreGraphics.CGDataProviderRelease
    _func.restype = None
    _func.argtypes = [
      CGDataProviderRef,
    ]
    CGDataProviderRelease._cfunc = _func

  return _func(provider)


CGColorSpaceRef = objc_id


def CGColorSpaceCreateDeviceRGB() -> CGColorSpaceRef:
  try:
    _func = CGColorSpaceCreateDeviceRGB._cfunc
  except AttributeError:
    _func = CoreGraphics.CGColorSpaceCreateDeviceRGB
    _func.restype = CGColorSpaceRef
    CGColorSpaceCreateDeviceRGB._cfunc = _func

  return _func()


def CGColorSpaceRelease(space: CGColorSpaceRef) -> None:
  try:
    _func = CGColorSpaceRelease._cfunc
  except AttributeError:
    _func = CoreGraphics.CGColorSpaceRelease
    _func.restype = None
    _func.argtypes = [
      CGColorSpaceRef,
    ]
    CGColorSpaceRelease._cfunc = _func

  return _func(space)


CGImageRef = objc_id


def CGImageCreate(
  width: ctypes.c_size_t,
  height: ctypes.c_size_t,
  bitsPerComponent: ctypes.c_size_t,
  bitsPerPixel: ctypes.c_size_t,
  bytesPerRow: ctypes.c_size_t,
  space: CGColorSpaceRef,
  bitmapInfo: ctypes.c_uint32,
  provider: CGDataProviderRef,
  decode: ctypes.POINTER(CGFloat),
  shouldInterpolate: ctypes.c_bool,
  intent: ctypes.c_int32,
) -> CGImageRef:
  try:
    _func = CGImageCreate._cfunc
  except AttributeError:
    _func = CoreGraphics.CGImageCreate
    _func.restype = CGImageRef
    _func.argtypes = [
      ctypes.c_size_t,
      ctypes.c_size_t,
      ctypes.c_size_t,
      ctypes.c_size_t,
      ctypes.c_size_t,
      CGColorSpaceRef,
      ctypes.c_uint32,
      CGDataProviderRef,
      ctypes.POINTER(CGFloat),
      ctypes.c_bool,
      ctypes.c_int32,
    ]
    CGImageCreate._cfunc = _func

  return _func(
    width,
    height,
    bitsPerComponent,
    bitsPerPixel,
    bytesPerRow,
    space,
    bitmapInfo,
    provider,
    decode,
    shouldInterpolate,
    intent,
  )


def CGImageRelease(image: CGImageRef) -> None:
  try:
    _func = CGImageRelease._cfunc
  except AttributeError:
    _func = CoreGraphics.CGImageRelease
    _func.restype = None
    _func.argtypes = [
      CGImageRef,
    ]
    CGImageRelease._cfunc = _func

  return _func(image)


class CALayerContentsGravity:
  # ref: [CALayer.rs - source](https://docs.rs/objc2-quartz-core/latest/src/objc2_quartz_core/generated/CALayer.rs.html#1143)
  center = _get_const('kCAGravityCenter')
  top = _get_const('kCAGravityTop')
  bottom = _get_const('kCAGravityBottom')
  left = _get_const('kCAGravityLeft')
  right = _get_const('kCAGravityRight')
  topLeft = _get_const('kCAGravityTopLeft')
  topRight = _get_const('kCAGravityTopRight')
  bottomLeft = _get_const('kCAGravityBottomLeft')
  bottomRight = _get_const('kCAGravityBottomRight')
  resize = _get_const('kCAGravityResize')
  resizeAspect = _get_const('kCAGravityResizeAspect')
  resizeAspectFill = _get_const('kCAGravityResizeAspectFill')


class CALayerContentsFilter:
  # ref: [CALayer.rs - source](https://docs.rs/objc2-quartz-core/latest/src/objc2_quartz_core/generated/CALayer.rs.html#1223)
  linear = _get_const('kCAFilterLinear')
  nearest = _get_const('kCAFilterNearest')
  trilinear = _get_const('kCAFilterTrilinear')


class HeatmapView(UIView):

  @objc_method
  def dealloc(self) -> None:
    # xxx: 呼ばない-> `send_super(__class__, self, 'dealloc')`
    print(f'\t\t- {NSStringFromClass(__class__)}: dealloc')
    pass

  @objc_method
  def initWithFrame_(self, frame: CGRect) -> ObjCInstance:
    self = ObjCInstance(
      send_super(
        __class__,
        self,
        'initWithFrame:',
        frame,
        restype=objc_id,
        argtypes=[CGRect],
      ))
    #print(f'\t{NSStringFromClass(__class__)}: initWithFrame_')
    if self is None:
      return None

    #self.showImage()
    return self

  @objc_method
  def showImage(self) -> None:
    print(f'\t{NSStringFromClass(__class__)}: showImage')
    '''
    rgb = [
      *[255,   0,   0], *[  0, 255,   0],  # 上の行: 赤, 緑
      *[  0,   0, 255], *[255, 255,   0],  # 下の行: 青, 黄
    ]  # yapf: disable
    '''
    rgb = bytes([
      *[255,   0,   0], *[  0, 255,   0],  # 上の行: 赤, 緑
      *[  0,   0, 255], *[255, 255,   0],  # 下の行: 青, 黄
    ])  # yapf: disable


    '''
    def _release_data(
      info: ctypes.c_void_p,
      data: ctypes.c_void_p,
      size: ctypes.c_size_t,
    ) -> None:
      pass

    _size = len(rgb)
    _data = (ctypes.c_uint8 * _size)(*rgb)
    _releaseData = CGDataProviderReleaseDataCallback(_release_data)

    provider = CGDataProviderCreateWithData(
      None,
      _data,
      _size,
      _releaseData,
    )
    '''

    #pdbr.state(NSData)
    data = NSData.dataWithBytes_length_(rgb, len(rgb))
    provider = CGDataProviderCreateWithCFData(data)

    space = CGColorSpaceCreateDeviceRGB()

    image = CGImageCreate(
      2,
      2,
      8,
      24,
      2 * 3,
      space,
      CGImageAlphaInfo.none,
      provider,
      None,
      False,
      CGColorRenderingIntent.renderingIntentDefault,
    )

    self.layer.contents = ObjCInstance(image)
    self.layer.contentsGravity = str(CALayerContentsGravity.resize)
    #self.layer.magnificationFilter = str(CALayerContentsFilter.nearest)

    # xxx: 様子見
    CGImageRelease(image)
    CGColorSpaceRelease(space)
    CGDataProviderRelease(provider)

  '''
  @objc_method
  def drawRect_(self, rect: CGRect) -> None:
    print(rect)
  '''

  @objc_method
  def graphicsImageRendererContext_(self, ctx: ObjCInstance) -> None:
    #print(ctx)
    self.layer.renderInContext_(ctx.CGContext)

  @objc_method
  def graphicsImageRenderer(self) -> None:
    weak_self = weakref.ref(self)
    #defaultFormat
    #preferredFormat
    #format = UIGraphicsRendererFormat.preferredFormat()
    bounds = self.bounds

    renderer = UIGraphicsImageRenderer.alloc().initWithBounds_(bounds)

    #pdbr.state(renderer)
    def actions(ctx_ptr: objc_id) -> None:
      if (strong_self := weak_self()) is None:
        return
      ctx = ObjCInstance(ctx_ptr)
      strong_self.graphicsImageRendererContext_(ctx)

    snapshot = renderer.imageWithActions_(actions)
    image = snapshot.CGImage

    pdbr.state(ObjCInstance(image))


class MainViewController(UIViewController):

  heatmapView: HeatmapView | ObjCInstance = objc_property()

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
    # --- View
    try:
      systemDarkGreen = UIColor.systemDarkGreenColor()
    except TypeError as e:
      systemDarkGreen = UIColor.systemDarkGreenColor

    #self.view.backgroundColor = systemDarkGreen

    #self.heatmapView = HeatmapView.new()
    self.heatmapView = HeatmapView.alloc().initWithFrame_(self.view.bounds)
    #self.heatmapView.backgroundColor = systemDarkGreen

    self.setupSubviewsLayout()
    #pdbr.state(self.heatmapView)
    #self.heatmapView.graphicsImageRenderer()
    #self.heatmapView.showImage()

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
    self.heatmapView.showImage()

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
    #pdbr.state(self.view)
    #pdbr.state(self.heatmapView.layer.contents)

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
    print(f'\t- {NSStringFromClass(__class__)}: didReceiveMemoryWarning')

  # --- private
  # --- layout
  @objc_method
  def setupSubviewsLayout(self) -> None:
    self.view.addSubview_(self.heatmapView)
    self.heatmapView.translatesAutoresizingMaskIntoConstraints = False
    autoresizingMask = UIViewAutoresizing.flexibleWidth | UIViewAutoresizing.flexibleHeight
    #self.heatmapView.autoresizingMask = autoresizingMask

    areaLayoutGuide = self.view.safeAreaLayoutGuide

    NSLayoutConstraint.activateConstraints_([
      self.heatmapView.centerXAnchor.constraintEqualToAnchor_(
        areaLayoutGuide.centerXAnchor),
      self.heatmapView.centerYAnchor.constraintEqualToAnchor_(
        areaLayoutGuide.centerYAnchor),
      self.heatmapView.widthAnchor.constraintEqualToAnchor_multiplier_(
        areaLayoutGuide.widthAnchor,
        1.0,
      ),
      self.heatmapView.heightAnchor.constraintEqualToAnchor_multiplier_(
        areaLayoutGuide.heightAnchor,
        1.0,
      ),
    ])


def main() -> None:

  from rbedge.app import App
  from objc_frameworks.UIKit import UIModalPresentationStyle

  main_vc = MainViewController.new()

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

