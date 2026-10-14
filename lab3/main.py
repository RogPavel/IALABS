import random
import pygame
from config import CONFIG, HEIGHT, WIDTH
from entities import Animal, Predator, Resource, Slider

# Инициализация Pygame
pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption(
    "Лабораторная работа №5: Миграция животных (модульная архитектура)"
)
clock = pygame.time.Clock()
font = pygame.font.SysFont("Arial", 16)

# --- ИНИЦИАЛИЗАЦИЯ ОБЪЕКТОВ ---
animals = [
    Animal(random.randint(100, WIDTH - 400), random.randint(100, HEIGHT - 100))
    for _ in range(CONFIG["num_animals"])
]
predators = [Predator()]
resources = [Resource(300, 300), Resource(850, 500)]

# Создание слайдеров панели управления
sx = WIDTH - 270
sliders = [
    Slider(
        sx,
        70,
        220,
        16,
        1.0,
        8.0,
        CONFIG["max_speed"],
        "Макс. скорость",
        font,
    ),
    Slider(
        sx,
        140,
        220,
        16,
        0.0,
        5.0,
        CONFIG["weight_cohesion"],
        "Центрирование (Cohesion)",
        font,
    ),
    Slider(
        sx,
        210,
        220,
        16,
        0.0,
        5.0,
        CONFIG["weight_alignment"],
        "Выравнивание (Alignment)",
        font,
    ),
    Slider(
        sx,
        280,
        220,
        16,
        0.0,
        5.0,
        CONFIG["weight_separation"],
        "Разделение (Separation)",
        font,
    ),
    Slider(
        sx,
        350,
        220,
        16,
        0.0,
        5.0,
        CONFIG["weight_foraging"],
        "Поиск ресурсов (Foraging)",
        font,
    ),
    Slider(
        sx,
        420,
        220,
        16,
        0.0,
        8.0,
        CONFIG["weight_predator"],
        "Угроза хищника (Avoid)",
        font,
    ),
]

# Главный игровой цикл
running = True
while running:
  for event in pygame.event.get():
    if event.type == pygame.QUIT:
      running = False
    for slider in sliders:
      slider.handle_event(event)

  # Синхронизация слайдеров с конфигом
  CONFIG["max_speed"] = sliders[0].val
  CONFIG["weight_cohesion"] = sliders[1].val
  CONFIG["weight_alignment"] = sliders[2].val
  CONFIG["weight_separation"] = sliders[3].val
  CONFIG["weight_foraging"] = sliders[4].val
  CONFIG["weight_predator"] = sliders[5].val

  # Отрисовка фона и интерфейсной панели
  screen.fill((25, 25, 25))
  ui_panel_rect = pygame.Rect(WIDTH - 300, 0, 300, HEIGHT)
  pygame.draw.rect(screen, (45, 45, 45), ui_panel_rect)
  pygame.draw.line(screen, (70, 70, 70), (WIDTH - 300, 0), (WIDTH - 300, HEIGHT), 2)

  title_surf = font.render(
      "ПАНЕЛЬ УПРАВЛЕНИЯ ПАРАМЕТРАМИ", True, (255, 255, 255)
  )
  screen.blit(title_surf, (WIDTH - 280, 25))

  for slider in sliders:
    slider.draw(screen)

  # Обновление и отрисовка ресурсов
  for res in resources:
    res.update()
    if res.active:
      pygame.draw.circle(
          screen, (50, 200, 50), (int(res.pos.x), int(res.pos.y)), res.radius, 2
      )
      r_txt = font.render("Ресурс", True, (50, 200, 50))
      screen.blit(r_txt, (int(res.pos.x) - 20, int(res.pos.y) - res.radius - 18))

  # Обновление и отрисовка хищников
  for p in predators:
    p.update(animals)
    pygame.draw.circle(
        screen, (220, 50, 50), (int(p.pos.x), int(p.pos.y)), 12
    )
    p_txt = font.render("Хищник", True, (220, 50, 50))
    screen.blit(p_txt, (int(p.pos.x) - 22, int(p.pos.y) - 25))

  # Обновление и отрисовка агентов
  for animal in animals:
    animal.behaviors(animals, resources, predators)
    animal.update()
    animal.draw(screen)

  pygame.display.flip()
  clock.tick(60)

pygame.quit()