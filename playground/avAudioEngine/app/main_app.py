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

TAU = pi * 2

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

    print(f'\t\t{NSStringFromClass(__class__)}: init')
    if self is None:
      return

    self.audioEngine = AVAudioEngine.new()
    self.sampleRate = 44100.0
    self.time = 0.0
    self.deltaTime = 0.0
    #self.sourceNode = None

    return self

  '''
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
  '''
    return kAudio_NoError
  '''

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
    #weak_self = weakref.ref(self)

    inputFormat = AVAudioFormat.alloc().initWithCommonFormat(
      self.format.commonFormat,
      sampleRate=self.sampleRate,
      channels=1,
      interleaved=self.format.isInterleaved(),
    )

    state = {
      #'time': 0.0,
      'time': self.time,
      'deltaTime': self.deltaTime,
    }

    #deltaTime = 1 / float(self.sampleRate)

    #@Block
    def renderBlock(
        isSilence: ctypes.c_bool,
        timestamp: ctypes.c_void_p,
        frameCount: ctypes.c_uint32,
        outputData: ctypes.POINTER(AudioBufferList),
    ) -> ctypes.c_int32:

      #_time = self.time  #state['time']
      #_time = state['time']

      abl = outputData.contents
      for frame in range(frameCount):
        #sampleVal = sin(440.0 * 2.0 * pi * self.time)
        #sampleVal = sin(440.0 * 2.0 * pi * _time)
        sampleVal = sin(440.0 * TAU * state['time'])
        #sampleVal = 0.5
        #_time += state['deltaTime']
        #_time += deltaTime
        #_time += self.deltaTime
        #self.time += self.deltaTime
        #self.time += deltaTime
        state['time'] += state['deltaTime']
        #print(sampleVal)

        for idx in range(abl.mNumberBuffers):
          buf_addr = (ctypes.addressof(abl.mBuffers) +
                      idx * ctypes.sizeof(AudioBuffer))
          audio_buf = AudioBuffer.from_address(buf_addr)
          buf = ctypes.cast(audio_buf.mData, ctypes.POINTER(ctypes.c_float))
          buf[frame] = sampleVal

      #state['time'] = _time
      #print(state['time'])
      #self.time = _time
      return kAudio_NoError

      #sampleVal = sin(440.0 * 2.0 * pi * self.time)

      #print('t')
      #print(state['time'])
      #state['time'] += state['deltaTime']

      #print(weak_self().time)
      '''
      return self.sourceNodeRenderBlock(
        isSilence,
        timestamp,
        frameCount,
        outputData,
      )
      '''
      '''
      if (strong_self := weak_self()) is None:
        # xxx: ずっと`None` なんでダメ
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
    '''
    #print(self.sourceNode)
    #sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(Block(self.sourceNodeRenderBlock))
    #sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)

    self.sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)

    self.audioEngine.attachNode_(self.sourceNode)
    '''
    self.audioEngine.connect_to_format_(
      sourceNode,
      self.mainMixer,
      inputFormat,
    )
    self.audioEngine.connect_to_format_(
      self.mainMixer,
      self.outputNode,
      None,
    )
    '''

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
    #self.synth.dispose()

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
    self.synth.dispose()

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

