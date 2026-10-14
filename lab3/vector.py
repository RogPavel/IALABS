import math


class Vector2D:
  """Класс для работы с 2D векторами и физикой движения"""

  def __init__(self, x, y):
    self.x = float(x)
    self.y = float(y)

  def add(self, v):
    self.x += v.x
    self.y += v.y

  def sub(self, v):
    self.x -= v.x
    self.y -= v.y

  def mult(self, n):
    self.x *= n
    self.y *= n

  def div(self, n):
    if n != 0:
      self.x /= n
      self.y /= n

  def mag(self):
    return math.hypot(self.x, self.y)

  def set_mag(self, magnitude):
    m = self.mag()
    if m != 0:
      self.mult(magnitude / m)

  def limit(self, max_val):
    if self.mag() > max_val:
      self.set_mag(max_val)

  def normalize(self):
    m = self.mag()
    if m != 0:
      self.div(m)

  @staticmethod
  def dist(v1, v2):
    return math.hypot(v1.x - v2.x, v1.y - v2.y)