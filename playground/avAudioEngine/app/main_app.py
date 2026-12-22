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
  NSObject,
  ObjCClass,
  ObjCInstance,
  objc_method,
  objc_property,
)  # api
from pyrubicon.objc import send_super, objc_id  # runtime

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


class Synthesizer(NSObject):

  audioEngine: AVAudioEngine | ObjCInstance = objc_property()
  sampleRate: float = objc_property(float)
  time: float = objc_property(float)
  deltaTime: float = objc_property(float)

  mainMixer: ObjCInstance = objc_property()
  outputNode: ObjCInstance = objc_property()
  format = objc_property()
  audioSource = objc_property()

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
    #pdbr.state(self.format)

  @objc_method
  def start(self) -> None:
    pass

  @objc_method
  def stop(self) -> None:
    pass


def main() -> None:

  synthesizer = Synthesizer.new()
  synthesizer.prepare()


if __name__ == '__main__':

  main()

  try:
    import gc
    gc.collect()
  except Exception as e:
    print('--- collect: error')
    print(f'{e}')

