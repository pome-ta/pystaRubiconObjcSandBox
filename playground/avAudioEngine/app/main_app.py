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
from math import sin, tau

from pyrubicon.objc import (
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


class ReleaseChecker(NSObject):
  """
  確認用: rubicon-objc で参照が解決され`dealloc` まで走るか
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


class RenderState:
  
  time: float = 0.0
  deltaTime: float = 0.0


class Synthesizer:

  _sourceNode: AVAudioSourceNode | None

  def __init__(self):

    self.audioEngine = AVAudioEngine.new()
    self.sampleRate = 44100.0
    self.time = 0.0
    self.deltaTime = 0.0
    self.rc = ReleaseChecker.new()

  @property
  def sourceNode(self) -> AVAudioSourceNode:

    try:
      return self._sourceNode
    except AttributeError:

      def renderBlock(
          isSilence: ctypes.c_bool,
          timestamp: ctypes.c_void_p,
          frameCount: ctypes.c_uint32,
          outputData: ctypes.POINTER(AudioBufferList),
      ) -> ctypes.c_int32:
        abl = outputData.contents
        for frame in range(frameCount):
          #sampleVal = sin(440.0 * TAU * state['time'])
          #state['time'] += state['deltaTime']
          #sampleVal = sin(440.0 * TAU * self.time)
          #self.time += self.deltaTime

          sampleVal = sin(440.0 * tau * RenderState.time)
          RenderState.time += RenderState.deltaTime

          for idx in range(abl.mNumberBuffers):
            buf_addr = (ctypes.addressof(abl.mBuffers) +
                        idx * ctypes.sizeof(AudioBuffer))
            audio_buf = AudioBuffer.from_address(buf_addr)
            buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
            buf[frame] = sampleVal

        return kAudio_NoError

      self._sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(
        renderBlock)

      return self._sourceNode

  def prepare(self) -> None:

    def initAudioEngene() -> None:
      self.mainMixer = self.audioEngine.mainMixerNode
      self.outputNode = self.audioEngine.outputNode
      self.format = self.outputNode.inputFormatForBus_(0)

      self.sampleRate = float(self.format.sampleRate)
      self.deltaTime = 1 / float(self.sampleRate)
      RenderState.deltaTime = 1 / float(self.sampleRate)

    initAudioEngene()

  '''
  def renderBlock(
      self,
      isSilence: ctypes.c_bool,
      timestamp: ctypes.c_void_p,
      frameCount: ctypes.c_uint32,
      outputData: ctypes.POINTER(AudioBufferList),
  ) -> ctypes.c_int32:
    #ge()
    state = {
      'time': 0.0,
      'deltaTime': 0.001,
    }

    def sourceNodeRenderBlock(
        isSilence: ctypes.c_bool,
        timestamp: ctypes.c_void_p,
        frameCount: ctypes.c_uint32,
        outputData: ctypes.POINTER(AudioBufferList),
    ) -> ctypes.c_int32:
      abl = outputData.contents
      for frame in range(frameCount):
        sampleVal = sin(440.0 * TAU * state['time'])
        state['time'] += state['deltaTime']
        #sampleVal = sin(440.0 * TAU * self.time)
        #self.time += self.deltaTime

        for idx in range(abl.mNumberBuffers):
          buf_addr = (ctypes.addressof(abl.mBuffers) +
                      idx * ctypes.sizeof(AudioBuffer))
          audio_buf = AudioBuffer.from_address(buf_addr)
          buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
          buf[frame] = sampleVal

      return kAudio_NoError

    return sourceNodeRenderBlock(
      isSilence,
      timestamp,
      frameCount,
      outputData,
    )
  '''

  def start(self) -> None:

    # xxx: `self` で取らない: 読み書きの遅さと、参照問題
    state = {
      'time': self.time,
      'deltaTime': self.deltaTime,
    }

    #print(self.deltaTime)

    def ge():

      print('ho')

    #@Block
    '''
    def renderBlock(
        isSilence: ctypes.c_bool,
        timestamp: ctypes.c_void_p,
        frameCount: ctypes.c_uint32,
        outputData: ctypes.POINTER(AudioBufferList),
    ) -> ctypes.c_int32:
      #ge()
      abl = outputData.contents
      for frame in range(frameCount):
        #sampleVal = sin(440.0 * TAU * state['time'])
        #state['time'] += state['deltaTime']
        #sampleVal = sin(440.0 * TAU * self.time)
        #self.time += self.deltaTime

        sampleVal = sin(440.0 * TAU * RenderState.time)
        RenderState.time += RenderState.deltaTime

        for idx in range(abl.mNumberBuffers):
          buf_addr = (ctypes.addressof(abl.mBuffers) +
                      idx * ctypes.sizeof(AudioBuffer))
          audio_buf = AudioBuffer.from_address(buf_addr)
          buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
          buf[frame] = sampleVal

      return kAudio_NoError
    '''

    inputFormat = AVAudioFormat.alloc().initWithCommonFormat(
      self.format.commonFormat,
      sampleRate=self.sampleRate,
      channels=1,
      interleaved=self.format.isInterleaved(),
    )

    #self.sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)

    self.audioEngine.attachNode_(self.sourceNode)
    self.audioEngine.connect_to_format_error_(
      self.sourceNode,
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

  #@objc_method
  def stop(self) -> None:

    self.audioEngine.stop()

  def dispose(self) -> None:
    #print(f'\t\t{NSStringFromClass(__class__)}: dispose')
    self.stop()


'''
class Synthesizer(NSObject):

  audioEngine: AVAudioEngine | ObjCInstance = objc_property()
  sampleRate: float = objc_property(float)
  time: float = objc_property(float)
  deltaTime: float = objc_property(float)
  mainMixer: ObjCInstance = objc_property()
  outputNode: ObjCInstance = objc_property()
  format: ObjCInstance = objc_property()
  sourceNode: AVAudioSourceNode = objc_property(weak=True)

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

    self.audioEngine = AVAudioEngine.new()
    self.sampleRate = 44100.0
    self.time = 0.0
    self.deltaTime = 0.0

    return self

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
    print(f'\t\t{NSStringFromClass(__class__)}: --- start')
    weak_self = weakref.ref(self)

    # xxx: `self` で取らない: 読み書きの遅さと、参照問題
    state = {
      'time': self.time,
      'deltaTime': self.deltaTime,
    }
    
    def ge():
      
      print('ho')

    #@Block
    def renderBlock(
        isSilence: ctypes.c_bool,
        timestamp: ctypes.c_void_p,
        frameCount: ctypes.c_uint32,
        outputData: ctypes.POINTER(AudioBufferList),
    ) -> ctypes.c_int32:
      ge()
      abl = outputData.contents
      for frame in range(frameCount):
        sampleVal = sin(440.0 * TAU * state['time'])
        state['time'] += state['deltaTime']
        

        for idx in range(abl.mNumberBuffers):
          buf_addr = (ctypes.addressof(abl.mBuffers) +
                      idx * ctypes.sizeof(AudioBuffer))
          audio_buf = AudioBuffer.from_address(buf_addr)
          buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
          buf[frame] = sampleVal

      return kAudio_NoError

    inputFormat = AVAudioFormat.alloc().initWithCommonFormat(
      self.format.commonFormat,
      sampleRate=self.sampleRate,
      channels=1,
      interleaved=self.format.isInterleaved(),
    )

    self.sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(
      renderBlock)

    self.audioEngine.attachNode_(self.sourceNode)
    self.audioEngine.connect_to_format_error_(
      self.sourceNode,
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
    print(f'\t\t{NSStringFromClass(__class__)}: --- stop')
    self.audioEngine.stop()

  @objc_method
  def dispose(self) -> None:
    #print(f'\t\t{NSStringFromClass(__class__)}: dispose')
    self.stop()
'''


class MainViewController(UIViewController):

  synth: Synthesizer | ObjCInstance = objc_property(object)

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

    #self.synth = Synthesizer.new()
    self.synth = Synthesizer()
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


if __name__ == '__main__':

  main()

  try:
    import gc
    gc.collect()
  except Exception as e:
    print('--- collect: error')
    print(f'{e}')

