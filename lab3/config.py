# --- ПАРАМЕТРЫ СРЕДЫ И АГЕНТОВ ---
WIDTH, HEIGHT = 1400, 850

CONFIG = {
    "num_animals": 45,
    "num_predators": 1,
    "max_speed": 4.0,
    "max_force": 0.15,
    # Веса поведения
    "weight_cohesion": 1.0,
    "weight_alignment": 1.0,
    "weight_separation": 1.5,
    "weight_foraging": 2.0,
    "weight_predator": 3.5,
    # Радиусы обзора
    "neighbor_dist": 50,
    "resource_detect_dist": 200,
    "predator_detect_dist": 150,
}