from .constants import _get_const


class CALayerContentsGravity:
  # ref: [CALayer.rs - source](https://docs.rs/objc2-quartz-core/latest/src/objc2_quartz_core/generated/CALayer.rs.html#1143)
  center = str(_get_const('kCAGravityCenter'))
  top = str(_get_const('kCAGravityTop'))
  bottom = str(_get_const('kCAGravityBottom'))
  left = str(_get_const('kCAGravityLeft'))
  right = str(_get_const('kCAGravityRight'))
  topLeft = str(_get_const('kCAGravityTopLeft'))
  topRight = str(_get_const('kCAGravityTopRight'))
  bottomLeft = str(_get_const('kCAGravityBottomLeft'))
  bottomRight = str(_get_const('kCAGravityBottomRight'))
  resize = str(_get_const('kCAGravityResize'))
  resizeAspect = str(_get_const('kCAGravityResizeAspect'))
  resizeAspectFill = str(_get_const('kCAGravityResizeAspectFill'))


class CALayerContentsFilter:
  # ref: [CALayer.rs - source](https://docs.rs/objc2-quartz-core/latest/src/objc2_quartz_core/generated/CALayer.rs.html#1223)
  linear = str(_get_const('kCAFilterLinear'))
  nearest = str(_get_const('kCAFilterNearest'))
  trilinear = str(_get_const('kCAFilterTrilinear'))

