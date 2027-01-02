# 📝 2027/01/02

## 音より画像が面倒かもしれん

下準備の面倒さよ、、、






# 📝 2027/01/01


## 画像生成

[CGDataProviderCreateWithData | Apple Developer Documentation](https://developer.apple.com/jp/documentation/coregraphics/cgdataprovider/init%28datainfo:data:size:releasedata:%29?language=objc)


[objc2_core_graphics - Rust](https://docs.rs/objc2-core-graphics/latest/objc2_core_graphics/)



# 📝 2026/12/30


## tap のbufferSize

取れる分だけ取るのか？

## 画像生成にチャレンジ


別ファイルにて検証


# 📝 2026/12/26

## `dealloc` が呼ばれる許容範囲？

Pythonista3 だと2回目に1回目の解決で走る場合がある。
a-shell でも問題なく処理はできているが、、、


一応、毎回走るようにする設計にするか、、、
処理があまりにも非効率の場合があるので、その時には要検討かな、、、


# 📝 2026/12/25


## Python のclass でもいけるかも？

getter するとか考えると、Python のみの方でもいいかも？
一旦両方で確認してく


## `self.time` とかの参照問題


ほぼ、global な感じで置くのが正義か？

```python
class RenderState:
  """
  インスタンス化せずにclass変数に対して更新
  """
  time: float = 0.0
  deltaTime: float = 0.0
```



# 📝 2026/12/24

## `NSObject` 継承のclass にする必要性、、、

無駄にこだわりすぎで重くなっちゃってるかな、、、？



## 高速化、、、？

どしよ。まずは計測方針を固めないとな、、、

`time.sleep` でもええんかな？


# 📝 2026/12/23

## ソース先


[Pythonista3 でAVAudioSourceNode を使って音を生成して鳴らそう! 前編 #Mobile - Qiita](https://qiita.com/pome-ta/items/92a41e15b8eec5b51fb3)

参照コードが点在しててようわからんくなってる





## 避難


<details>

<summary> `RenderBlock` 内の`self` 挙動確認時の変数こねこね </summary>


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
import weakref
from math import sin, pi

from pyrubicon.objc import (
  Block,
  NSObject,
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
)  # api
from pyrubicon.objc import send_super, objc_id  # runtime
from pyrubicon.objc.types import with_preferred_encoding

from objc_frameworks.Foundation import NSStringFromClass

from rbedge import pdbr

__all__: list[str] = [
  'main',
]

# --- core Audio
AVAudioEngine = ObjCClass('AVAudioEngine')
AVAudioFormat = ObjCClass('AVAudioFormat')
AVAudioSourceNode = ObjCClass('AVAudioSourceNode')

#AVAudioMixerNode = ObjCClass('AVAudioMixerNode')  # use in Annotations
#AVAudioOutputNode = ObjCClass('AVAudioOutputNode')  # use in Annotations

# --- ViewController
UIViewController = ObjCClass('UIViewController')
NSLayoutConstraint = ObjCClass('NSLayoutConstraint')
UIColor = ObjCClass('UIColor')

kAudio_NoError: ctypes.c_int32 | int = 0

_AudioBuffer_encoding = b'{AudioBuffer=II^v}'


@with_preferred_encoding(_AudioBuffer_encoding)
class AudioBuffer(ctypes.Structure):
  _fields_ = [
    ('mNumberChannels', ctypes.c_uint32),
    ('mDataByteSize', ctypes.c_uint32),
    ('mData', ctypes.c_void_p),
  ]


_AudioBufferList_encoding = b'{AudioBufferList=I[1{AudioBuffer=II^v}]}'


@with_preferred_encoding(_AudioBufferList_encoding)
class AudioBufferList(ctypes.Structure):
  _fields_ = [
    ('mNumberBuffers', ctypes.c_uint32),
    ('mBuffers', AudioBuffer * 1),
  ]


class Synthesizer(NSObject):

  audioEngine: AVAudioEngine | ObjCInstance = objc_property()
  sampleRate: float = objc_property(float)
  time: float = objc_property(float)
  deltaTime: float = objc_property(float)
  mainMixer: ObjCInstance = objc_property()
  outputNode: ObjCInstance = objc_property()
  format = objc_property()
  #sourceNode: AVAudioSourceNode = objc_property(weak=True)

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

    print(f'\t\t{NSStringFromClass(__class__)}: init')
    if self is None:
      return

    self.audioEngine = AVAudioEngine.new()
    self.sampleRate = 44100.0
    self.time = 0.0
    self.deltaTime = 0.0
    #self.sourceNode = None

    return self

  @objc_method
  def sourceNodeRenderBlock(
    self,
    isSilence: ctypes.c_bool,
    timestamp: ctypes.c_void_p,
    frameCount: ctypes.c_uint32,
    outputData: ctypes.c_void_p,
  ) -> ctypes.c_int32:
    print('sourceNodeRenderBlock')
    '''
    abl = outputData.contents
    for frame in range(frameCount):

      #sampleVal = sin(440.0 * 2.0 * pi * self.time)
      sampleVal = 0.5
      #self.time += self.deltaTime

      for idx in range(abl.mNumberBuffers):
        buf_addr = (ctypes.addressof(abl.mBuffers) +
                    idx * ctypes.sizeof(AudioBuffer))
        audio_buf = AudioBuffer.from_address(buf_addr)
        buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
        buf[frame] = sampleVal
    '''

    return kAudio_NoError

  @objc_method
  def prepare(self) -> None:

    def initAudioEngene() -> None:
      self.mainMixer = self.audioEngine.mainMixerNode
      self.outputNode = self.audioEngine.outputNode
      self.format = self.outputNode.inputFormatForBus_(0)

      self.sampleRate = float(self.format.sampleRate)
      self.deltaTime = 1 / float(self.sampleRate)

    initAudioEngene()

  @objc_method
  def start(self) -> None:
    print(f'\t\t{NSStringFromClass(__class__)}: start')
    weak_self = weakref.ref(self)

    inputFormat = AVAudioFormat.alloc().initWithCommonFormat(
      self.format.commonFormat,
      sampleRate=self.sampleRate,
      channels=1,
      interleaved=self.format.isInterleaved(),
    )

    #@Block
    def renderBlock(
      isSilence: ctypes.c_bool,
      timestamp: ctypes.c_void_p,
      frameCount: ctypes.c_uint32,
      outputData: ctypes.c_void_p,
    ) -> ctypes.c_int32:

      print('t')
      #print(weak_self().time)
      '''
      return self.sourceNodeRenderBlock(
        isSilence,
        timestamp,
        frameCount,
        outputData,
      )
      '''
      return kAudio_NoError
      '''
      if (strong_self := weak_self()) is None:
        # xxx: ずっと`None` なんでダメ
        print('t')
        return kAudio_NoError
      else:
        print('f')
        return kAudio_NoError
      '''

    '''
    sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(
      Block(
        self.sourceNodeRenderBlock,
        ctypes.c_int32,
        *[
          ctypes.c_bool,
          ctypes.c_void_p,
          ctypes.c_uint32,
          ctypes.POINTER(AudioBufferList),
        ],
      ))
    '''
    '''
    self.sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(
      Block(
        self.sourceNodeRenderBlock,
        ctypes.c_int32,
        *[
          ctypes.c_bool,
          ctypes.c_void_p,
          ctypes.c_uint32,
          ctypes.c_void_p,
        ],
      ))
    '''

    sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(
      Block(
        lambda isSilence, timestamp, frameCount, outputData: strong_self.
        sourceNodeRenderBlock(
          isSilence,
          timestamp,
          frameCount,
          outputData,
        ) if (strong_self := weak_self()
              ) is None else strong_self.sourceNodeRenderBlock(
                isSilence,
                timestamp,
                frameCount,
                outputData,
              ),
        ctypes.c_int32,
        *[
          ctypes.c_bool,
          ctypes.c_void_p,
          ctypes.c_uint32,
          ctypes.c_void_p,
        ],
      ))

    #print(self.sourceNode)
    #sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(Block(self.sourceNodeRenderBlock))
    #sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)
    #sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)

    self.audioEngine.attachNode_(sourceNode)
    self.audioEngine.connect_to_format_error_(
      sourceNode,
      self.mainMixer,
      inputFormat,
      None,
    )
    self.audioEngine.connect_to_format_error_(
      self.mainMixer,
      self.outputNode,
      None,
      None,
    )
    self.mainMixer.outputVolume = 0.5

    self.audioEngine.prepare()

    try:
      self.audioEngine.startAndReturnError_(None)
    except Exception as e:
      print(f'{e}: エラー')

  @objc_method
  def stop(self) -> None:
    print(f'\t\t{NSStringFromClass(__class__)}: stop')
    #pdbr.state(self.audioEngine)
    self.audioEngine.stop()
    #self.audioEngine.detachNode_(self.sourceNode)
    #self.sourceNode = None

  @objc_method
  def dispose(self) -> None:
    print(f'\t\t{NSStringFromClass(__class__)}: dispose')
    self.stop()


class MainViewController(UIViewController):

  synth: Synthesizer | ObjCInstance = objc_property()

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
    #print(f'{NSStringFromClass(__class__)}: loadView')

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

    self.synth = Synthesizer.new()
    self.synth.prepare()
    self.synth.start()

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
    #self.synth.start()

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
    #self.synth.stop()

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
    # print(f'\t{NSStringFromClass(__class__)}: viewWillDisappear_')
    self.synth.dispose()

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
    #self.synth.dispose()

  @objc_method
  def didReceiveMemoryWarning(self) -> None:
    send_super(
      __class__,
      self,
      'didReceiveMemoryWarning',
      restype=None,
    )
    print(f'\t{NSStringFromClass(__class__)}: didReceiveMemoryWarning')

  # --- private
  # --- layout
  @objc_method
  def setupSubviewsLayout(self) -> None:
    # ↓ 仮置き
    self.contentView.addSubview_(subView)
    subView.translatesAutoresizingMaskIntoConstraints = False

    centerXAnchor = subView.centerXAnchor.constraintEqualToAnchor_(
      self.contentView.centerXAnchor)

    centerYAnchor = subView.centerYAnchor.constraintEqualToAnchor_(
      self.contentView.centerYAnchor)

    NSLayoutConstraint.activateConstraints_([
      centerXAnchor,
      centerYAnchor,
    ])


def main() -> None:

  from rbedge.app import App
  from objc_frameworks.UIKit import UIModalPresentationStyle

  main_vc = MainViewController.new()

  presentation_style = UIModalPresentationStyle.pageSheet

  app = App.alloc().initWithViewController_(main_vc)
  app.presentWithStyle_(presentation_style)
  '''
  synth = Synthesizer.new()
  synth.prepare()
  synth.start()
  '''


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

# 📝 2026/12/22


## 参考コード


[CoreAudioExamples/CoreAudioExamples/Samples/Synthesizer/Synthesizer.swift at main · TokyoYoshida/CoreAudioExamples · GitHub](https://github.com/TokyoYoshida/CoreAudioExamples/blob/main/CoreAudioExamples/Samples/Synthesizer/Synthesizer.swift)


## リファレンス

1ソースに全て詰め込むか？

[objc2_core_audio_types - Rust](https://docs.rs/objc2-core-audio-types/latest/aarch64-apple-ios/objc2_core_audio_types/index.html)


