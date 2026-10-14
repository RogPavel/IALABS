import math
import random
import pygame
from config import CONFIG, HEIGHT, WIDTH
from vector import Vector2D


class Slider:
  """Интерактивный слайдер для панели управления"""

  def __init__(self, x, y, w, h, min_val, max_val, val, label, font):
    self.rect = pygame.Rect(x, y, w, h)
    self.min_val = min_val
    self.max_val = max_val
    self.val = val
    self.label = label
    self.font = font
    self.dragging = False

  def handle_event(self, event):
    if event.type == pygame.MOUSEBUTTONDOWN:
      if self.rect.collidepoint(event.pos):
        self.dragging = True
        self.update_value(event.pos[0])
    elif event.type == pygame.MOUSEBUTTONUP:
      self.dragging = False
    elif event.type == pygame.MOUSEMOTION:
      if self.dragging:
        self.update_value(event.pos[0])

  def update_value(self, mouse_x):
    rel_x = max(0, min(mouse_x - self.rect.x, self.rect.w))
    self.val = self.min_val + (rel_x / self.rect.w) * (
        self.max_val - self.min_val
    )

  def draw(self, surface):
    txt = f"{self.label}: {self.val:.2f}"
    txt_surf = self.font.render(txt, True, (220, 220, 220))
    surface.blit(txt_surf, (self.rect.x, self.rect.y - 20))

    pygame.draw.rect(surface, (100, 100, 100), self.rect, border_radius=3)
    fill_w = int(
        (self.val - self.min_val)
        / (self.max_val - self.min_val)
        * self.rect.w
    )
    handle_rect = pygame.Rect(self.rect.x, self.rect.y, fill_w, self.rect.h)
    pygame.draw.rect(surface, (70, 130, 250), handle_rect, border_radius=3)


class Resource:
  """Зона ресурсов (пища/вода) с сезонным циклом"""

  def __init__(self, x, y, radius=45):
    self.pos = Vector2D(x, y)
    self.radius = radius
    self.active = True
    self.timer = 0
    self.max_timer = 350

  def update(self):
    self.timer += 1
    if self.timer > self.max_timer:
      self.active = not self.active
      self.timer = 0
      if self.active:
        self.pos.x = random.randint(100, WIDTH - 350)
        self.pos.y = random.randint(100, HEIGHT - 100)


class Predator:
  """Хищник, преследующий группу животных"""

  def __init__(self):
    self.pos = Vector2D(
        random.randint(200, WIDTH - 400), random.randint(200, HEIGHT - 200)
    )
    self.vel = Vector2D(random.uniform(-2, 2), random.uniform(-2, 2))
    self.acc = Vector2D(0, 0)
    self.max_speed = 3.6

  def update(self, animals):
    if animals:
      center_x = sum(a.pos.x for a in animals) / len(animals)
      center_y = sum(a.pos.y for a in animals) / len(animals)
      target = Vector2D(center_x, center_y)

      desired = Vector2D(target.x - self.pos.x, target.y - self.pos.y)
      desired.set_mag(self.max_speed)
      steer = Vector2D(desired.x - self.vel.x, desired.y - self.vel.y)
      steer.limit(0.15)
      self.acc.add(steer)

    self.vel.add(self.acc)
    self.vel.limit(self.max_speed)
    self.pos.add(self.vel)
    self.acc.mult(0)

    if self.pos.x < 0 or self.pos.x > WIDTH - 300:
      self.vel.x *= -1
    if self.pos.y < 0 or self.pos.y > HEIGHT:
      self.vel.y *= -1


class Animal:
  """Агент-животное с логикой Boids и поиском ресурсов"""

  def __init__(self, x, y):
    self.pos = Vector2D(x, y)
    self.vel = Vector2D(random.uniform(-1, 1), random.uniform(-1, 1))
    self.acc = Vector2D(0, 0)

  def apply_force(self, force):
    self.acc.add(force)

  def update(self):
    self.vel.add(self.acc)
    self.vel.limit(CONFIG["max_speed"])
    self.pos.add(self.vel)
    self.acc.mult(0)
    self.edges()

  def edges(self):
    margin = 40
    steering = Vector2D(0, 0)
    if self.pos.x < margin:
      steering.x = CONFIG["max_speed"]
    elif self.pos.x > WIDTH - 300 - margin:
      steering.x = -CONFIG["max_speed"]
    if self.pos.y < margin:
      steering.y = CONFIG["max_speed"]
    elif self.pos.y > HEIGHT - margin:
      steering.y = -CONFIG["max_speed"]
    steering.limit(CONFIG["max_force"])
    self.apply_force(steering)

  def behaviors(self, animals, resources, predators):
    cohesion = self.cohere(animals)
    alignment = self.align(animals)
    separation = self.separate(animals)

    cohesion.mult(CONFIG["weight_cohesion"])
    alignment.mult(CONFIG["weight_alignment"])
    separation.mult(CONFIG["weight_separation"])

    self.apply_force(cohesion)
    self.apply_force(alignment)
    self.apply_force(separation)

    foraging = self.forage(resources)
    foraging.mult(CONFIG["weight_foraging"])
    self.apply_force(foraging)

    for predator in predators:
      avoid_predator = self.avoid(predator)
      avoid_predator.mult(CONFIG["weight_predator"])
      self.apply_force(avoid_predator)

  def seek(self, target):
    desired = Vector2D(target.x - self.pos.x, target.y - self.pos.y)
    desired.set_mag(CONFIG["max_speed"])
    steer = Vector2D(desired.x - self.vel.x, desired.y - self.vel.y)
    steer.limit(CONFIG["max_force"])
    return steer

  def avoid(self, predator):
    dist = Vector2D.dist(self.pos, predator.pos)
    steer = Vector2D(0, 0)
    if dist < CONFIG["predator_detect_dist"]:
      desired = Vector2D(self.pos.x - predator.pos.x, self.pos.y - predator.pos.y)
      desired.set_mag(CONFIG["max_speed"])
      steer = Vector2D(desired.x - self.vel.x, desired.y - self.vel.y)
      steer.limit(CONFIG["max_force"] * 1.5)
    return steer

  def forage(self, resources):
    closest_res = None
    min_dist = float("inf")
    for res in resources:
      if res.active:
        d = Vector2D.dist(self.pos, res.pos)
        if d < min_dist and d < CONFIG["resource_detect_dist"]:
          min_dist = d
          closest_res = res
    if closest_res:
      return self.seek(closest_res.pos)
    return Vector2D(0, 0)

  def cohere(self, animals):
    sum_pos = Vector2D(0, 0)
    count = 0
    for other in animals:
      d = Vector2D.dist(self.pos, other.pos)
      if 0 < d < CONFIG["neighbor_dist"]:
        sum_pos.add(other.pos)
        count += 1
    if count > 0:
      sum_pos.div(count)
      return self.seek(sum_pos)
    return Vector2D(0, 0)

  def align(self, animals):
    sum_vel = Vector2D(0, 0)
    count = 0
    for other in animals:
      d = Vector2D.dist(self.pos, other.pos)
      if 0 < d < CONFIG["neighbor_dist"]:
        sum_vel.add(other.vel)
        count += 1
    if count > 0:
      sum_vel.div(count)
      sum_vel.set_mag(CONFIG["max_speed"])
      steer = Vector2D(sum_vel.x - self.vel.x, sum_vel.y - self.vel.y)
      steer.limit(CONFIG["max_force"])
      return steer
    return Vector2D(0, 0)

  def separate(self, animals):
    steer = Vector2D(0, 0)
    count = 0
    for other in animals:
      d = Vector2D.dist(self.pos, other.pos)
      if 0 < d < CONFIG["neighbor_dist"] / 2:
        diff = Vector2D(self.pos.x - other.pos.x, self.pos.y - other.pos.y)
        diff.normalize()
        diff.div(d)
        steer.add(diff)
        count += 1
    if count > 0:
      steer.div(count)
    if steer.mag() > 0:
      steer.set_mag(CONFIG["max_speed"])
      steer.sub(self.vel)
      steer.limit(CONFIG["max_force"])
    return steer

  def draw(self, surface):
    angle = math.atan2(self.vel.y, self.vel.x)
    x, y = self.pos.x, self.pos.y
    p1 = (x + 10 * math.cos(angle), y + 10 * math.sin(angle))
    p2 = (x + 6 * math.cos(angle + 2.5), y + 6 * math.sin(angle + 2.5))
    p3 = (x + 6 * math.cos(angle - 2.5), y + 6 * math.sin(angle - 2.5))
    pygame.draw.polygon(surface, (50, 150, 250), [p1, p2, p3])