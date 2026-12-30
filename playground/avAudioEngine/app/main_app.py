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
from pyrubicon.objc.types import with_preferred_encoding

from objc_frameworks.Foundation import NSStringFromClass
from objc_frameworks.UIKit import (
  UIControlEvents,  # .UIControl
  UILayoutConstraintAxis,  # .UIView
  UIStackViewAlignment,  # .UIStackView
)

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
UISegmentedControl = ObjCClass('UISegmentedControl')
UILabel = ObjCClass('UILabel')
UISlider = ObjCClass('UISlider')
UISwitch = ObjCClass('UISwitch')
UIStackView = ObjCClass('UIStackView')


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


# --- audio

WAVE_TYPES = [
  'sine',
  'triangle',
  'sawtooth',
  'square',
  'whiteNoise',
]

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


class RenderState:
  """
  インスタンス化せずにclass変数に対して更新
  """
  time: float = 0.0
  deltaTime: float = 0.0


class OscillatorState:
  """
  インスタンス化せずにclass変数に対して更新
  """
  tone: float = 440.0
  amplitude: float = 0.5
  type: int = 0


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


class Oscillator:

  def __init__(self, wave_type: int = None):
    self._wave_type = wave_type

    match self.wave_type:
      case 0:
        _callback = self.sine
      case 1:
        _callback = self.triangle
      case 2:
        _callback = self.sawtooth
      case 3:
        _callback = self.square
      case 4:
        _callback = self.whiteNoise
      case _:
        _callback = self.sine

    self._callback = _callback

    #print('Oscillator:')
    #self.rc = ReleaseChecker.new()

  def signal(self, time: float) -> float:
    return self._callback(time)

  def update_tone(self):
    # wip: なだらかな変化: 今後実装検討
    pass

  @property
  def wave_type(self) -> int:
    if self._wave_type is None:  # xxx: 不要？処理が重複？
      self._wave_type = OscillatorState.type
    return self._wave_type

  @wave_type.setter
  def wave_type(self, set_type: int = None) -> None:
    if set_type is not None:
      wave_type = set_type
    else:
      wave_type = OscillatorState.type
    self._wave_type = wave_type

  @classmethod
  def signal_by_type(cls, wave_type: int = None) -> Callable[[float], float]:
    return cls(wave_type).signal

  @staticmethod
  def sine(time: float) -> float:
    wave = sin(OscillatorState.tone * tau * time)
    return wave

  @staticmethod
  def triangle(time: float) -> float:
    amplitude = 1.0
    period = 1.0 / OscillatorState.tone
    currentTime = time % period
    value = currentTime / period
    result = 0.0
    if value < 0.25:
      result = value * 4
    elif value < 0.75:
      result = 2.0 - (value * 4.0)
    else:
      result = value * 4 - 4.0
    wave = amplitude * result
    return wave

  @staticmethod
  def sawtooth(time: float) -> float:
    amplitude = 1.0
    period = 1.0 / OscillatorState.tone
    currentTime = time % period
    wave = amplitude * ((currentTime / period) * 2 - 1.0)
    return wave

  @staticmethod
  def square(time: float) -> float:
    amplitude = 1.0
    period = 1.0 / OscillatorState.tone
    currentTime = time % period
    if (currentTime / period) < 0.5:
      wave = amplitude
    else:
      wave = -1.0 * amplitude
    return wave

  @staticmethod
  def whiteNoise(_time: float) -> float:
    wave = uniform(-1.0, 1.0)
    return wave


class Synthesizer:

  _sourceNode: AVAudioSourceNode | None

  def __init__(self):

    self.audioEngine = AVAudioEngine.new()
    self.sampleRate = 44100.0
    self.is_running = False
    print('\t- Synthesizer:')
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
        buffers_ptr = ctypes.cast(
          abl.mBuffers,
          ctypes.POINTER(AudioBuffer),
        )
        signal = Oscillator.signal_by_type()
        print('h')

        for frame in range(frameCount):
          sampleVal = signal(RenderState.time)
          RenderState.time += RenderState.deltaTime

          for idx in range(abl.mNumberBuffers):
            buf = ctypes.cast(
              buffers_ptr[idx].mData,
              ctypes.POINTER(ctypes.c_float),
            )
            buf[frame] = sampleVal

        return kAudio_NoError

      _sourceNode = AVAudioSourceNode.alloc().initWithRenderBlock_(renderBlock)
      self._sourceNode = _sourceNode
      return self._sourceNode

  def nodeTapBlock(self, buffer: ObjCInstance, when: ObjCInstance) -> None:

    if (channelData := buffer.floatChannelData) is None:
      return  # xxx: `None` ではない気がするが、、、
    frameLength = int(buffer.frameLength)
    channelCount = int(buffer.format.channelCount)

    # xxx: `bufferSize` 分のみ取得
    frame_range = range(frames if (
      frames := TapBufferState.size) < frameLength else frameLength)
    channel_range = range(channelCount)
    print(self.is_running)

    samples = [[channelData[ch][idx] for idx in frame_range]
               for ch in channel_range]

  def prepare(self) -> None:

    def initAudioEngene() -> None:
      self.mainMixer = self.audioEngine.mainMixerNode
      self.outputNode = self.audioEngine.outputNode
      self.format = self.outputNode.inputFormatForBus_(0)

      self.sampleRate = float(self.format.sampleRate)
      RenderState.deltaTime = 1 / float(self.sampleRate)

    initAudioEngene()

  def start(self) -> None:
    print(f'\t\t{self.__class__.__name__}: --- start')
    # todo: `[unowned self]` block 対応
    weak_self = weakref.ref(self)

    inputFormat = AVAudioFormat.alloc().initWithCommonFormat(
      self.format.commonFormat,
      sampleRate=self.sampleRate,
      channels=1,
      interleaved=self.format.isInterleaved(),
    )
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

    def tapBlock(buffer: objc_id, when: objc_id) -> None:
      if (strong_self := weak_self()) is None:
        print(f'--- tapBlock:{strong_self=} ---')
        return

      strong_self.nodeTapBlock(ObjCInstance(buffer), ObjCInstance(when))

    success = self.mainMixer.installTapOnBus(
      0,
      bufferSize=TapBufferState.size,
      format=None,
      error=None,
      block=tapBlock,
    )

    self.audioEngine.prepare()  # xxx: 不要かも、、、
    self.play()

  def play(self) -> None:
    print(f'\t\t{self.__class__.__name__}: --- play\t▶︎')
    if not self.audioEngine.isRunning():
      try:
        self.audioEngine.startAndReturnError_(None)
      except Exception as e:
        print(f'{e}: エラー')

    self.is_running = True

  def pause(self) -> None:
    print(f'\t\t{self.__class__.__name__}: --- pause\t▪︎')
    self.audioEngine.pause()

  def togglePlayback(self, toggle: bool) -> None:
    self.play() if toggle else self.pause()

  def stop(self) -> None:
    if self.is_running:  # xxx: ただの重複表示回避
      self.is_running = False
      print(f'\t\t{self.__class__.__name__}: --- stop')
    self.audioEngine.stop()

  def dispose(self) -> None:
    self.stop()


class MainViewController(UIViewController):

  synth: Synthesizer | ObjCInstance = objc_property(object)
  segmentedControl: UISegmentedControl | ObjCInstance = objc_property()
  label: UILabel | ObjCInstance = objc_property()
  #frequencySlider: UISlider | ObjCInstance = objc_property()
  slider: UISlider | ObjCInstance = objc_property()
  toggle: UISwitch | ObjCInstance = objc_property()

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

    _value = OscillatorState.tone

    segmentedControl = UISegmentedControl.alloc().initWithItems_(WAVE_TYPES)
    segmentedControl.selectedSegmentIndex = OscillatorState.type
    segmentedControl.addTarget_action_forControlEvents_(
      self,
      SEL('selectedSegmentDidChange:'),
      UIControlEvents.valueChanged,
    )

    label = UILabel.new()
    label.text = f'frequency: {_value:.2f}'

    slider = UISlider.new()
    slider.minimumValue = 110.0
    slider.maximumValue = 880.0
    slider.value = _value
    slider.addTarget(
      self,
      action=SEL('sliderValueDidChange:'),
      forControlEvents=UIControlEvents.valueChanged,
    )

    toggle = UISwitch.new()
    toggle.addTarget_action_forControlEvents_(
      self,
      SEL('switchValueDidChange:'),
      UIControlEvents.valueChanged,
    )

    self.segmentedControl = segmentedControl
    self.slider = slider
    self.label = label
    self.toggle = toggle

    self.synth = Synthesizer()
    self.synth.prepare()
    self.synth.start()

    self.setupSubviewsLayout()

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
    self.toggle.setOn_animated_(self.synth.is_running, True)
    self.synth.dispose()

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
    #self.synth.dispose()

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
    print(f'\t- {NSStringFromClass(__class__)}: didReceiveMemoryWarning')

  # --- private
  # --- layout
  @objc_method
  def setupSubviewsLayout(self) -> None:
    stackView = UIStackView.alloc().initWithArrangedSubviews_([
      self.segmentedControl,
      self.label,
      self.slider,
      self.toggle,
    ])
    #stackView.backgroundColor = UIColor.systemDarkGreenColor()
    stackView.axis = UILayoutConstraintAxis.vertical
    stackView.alignment = UIStackViewAlignment.center
    stackView.spacing = 32.0

    stackView.translatesAutoresizingMaskIntoConstraints = False
    self.segmentedControl.translatesAutoresizingMaskIntoConstraints = False
    self.label.translatesAutoresizingMaskIntoConstraints = False
    self.slider.translatesAutoresizingMaskIntoConstraints = False
    #self.toggle.translatesAutoresizingMaskIntoConstraints = False

    areaLayoutGuide = self.view.safeAreaLayoutGuide
    self.view.addSubview_(stackView)

    # --- stackView
    NSLayoutConstraint.activateConstraints_([
      stackView.centerXAnchor.constraintEqualToAnchor_(
        areaLayoutGuide.centerXAnchor),
      stackView.centerYAnchor.constraintEqualToAnchor_(
        areaLayoutGuide.centerYAnchor),
      stackView.leadingAnchor.constraintEqualToAnchor_constant_(
        areaLayoutGuide.leadingAnchor,
        24.0,
      ),
      stackView.trailingAnchor.constraintEqualToAnchor_constant_(
        areaLayoutGuide.trailingAnchor,
        -24.0,
      ),
    ])
    # --- segmentedControl
    NSLayoutConstraint.activateConstraints_([
      self.segmentedControl.leadingAnchor.constraintEqualToAnchor_(
        stackView.leadingAnchor),
      self.segmentedControl.trailingAnchor.constraintEqualToAnchor_(
        stackView.trailingAnchor),
    ])
    # --- label
    NSLayoutConstraint.activateConstraints_([
      self.label.leadingAnchor.constraintEqualToAnchor_(
        stackView.leadingAnchor),
      self.label.trailingAnchor.constraintEqualToAnchor_(
        stackView.trailingAnchor),
    ])
    # --- slider
    NSLayoutConstraint.activateConstraints_([
      self.slider.leadingAnchor.constraintEqualToAnchor_(
        stackView.leadingAnchor),
      self.slider.trailingAnchor.constraintEqualToAnchor_(
        stackView.trailingAnchor),
    ])
    # --- switch
    NSLayoutConstraint.activateConstraints_([
      self.toggle.centerXAnchor.constraintEqualToAnchor_(
        stackView.centerXAnchor),
    ])

  @objc_method
  def selectedSegmentDidChange_(self, segmentedControl) -> None:
    index = segmentedControl.selectedSegmentIndex
    OscillatorState.type = index

  @objc_method
  def sliderValueDidChange_(self, slider) -> None:
    value = int(slider.value * 100) / 100
    OscillatorState.tone = value
    self.label.text = f'frequency: {value:.2f}'

  @objc_method
  def switchValueDidChange_(self, aSwitch) -> None:
    toggle = aSwitch.isOn()
    self.synth.togglePlayback(toggle)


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

