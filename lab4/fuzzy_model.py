import numpy as np


def trimf(x, abcd):
    """Надежная функция принадлежности, совместимая с NumPy 2.x"""
    a, b, c, d = abcd
    y = np.zeros_like(x, dtype=float)

    if b > a:
        idx = (x >= a) & (x < b)
        y[idx] = (x[idx] - a) / (b - a)

    idx = (x >= b) & (x <= c)
    y[idx] = 1.0

    if d > c:
        idx = (x > c) & (x <= d)
        y[idx] = (d - x[idx]) / (d - c)

    return y


# Базовые шкалы (вселенные)
x_temp = np.linspace(-10, 40, 500)
x_hum = np.linspace(0, 100, 500)
x_wind = np.linspace(0, 30, 500)
x_time = np.linspace(0, 12, 600)

# Функции принадлежности
temp_low = trimf(x_temp, [-10, -10, 5, 15])
temp_med = trimf(x_temp, [10, 18, 22, 28])
temp_high = trimf(x_temp, [23, 30, 40, 40])

hum_low = trimf(x_hum, [0, 0, 25, 45])
hum_med = trimf(x_hum, [35, 50, 50, 65])
hum_high = trimf(x_hum, [55, 75, 100, 100])

# Пересчитанные термы ветра под шкалу до 30 м/с
wind_low = trimf(x_wind, [0, 0, 3, 8])
wind_med = trimf(x_wind, [5, 10, 12, 17])
wind_high = trimf(x_wind, [14, 20, 30, 30])

time_short = trimf(x_time, [0, 0, 1.5, 3.5])
time_med = trimf(x_time, [2.5, 5, 5, 7.5])
time_long = trimf(x_time, [6.5, 9, 12, 12])


def compute_drying_time(temp_input, humidity_input, wind_input):
    # 1. Фаззификация (принудительно переводим в скаляры)
    t_low = float(np.atleast_1d(np.interp(temp_input, x_temp, temp_low))[0])
    t_med = float(np.atleast_1d(np.interp(temp_input, x_temp, temp_med))[0])
    t_high = float(np.atleast_1d(np.interp(temp_input, x_temp, temp_high))[0])

    h_low = float(np.atleast_1d(np.interp(humidity_input, x_hum, hum_low))[0])
    h_med = float(np.atleast_1d(np.interp(humidity_input, x_hum, hum_med))[0])
    h_high = float(np.atleast_1d(np.interp(humidity_input, x_hum, hum_high))[0])

    w_low = float(np.atleast_1d(np.interp(wind_input, x_wind, wind_low))[0])
    w_med = float(np.atleast_1d(np.interp(wind_input, x_wind, wind_med))[0])
    w_high = float(np.atleast_1d(np.interp(wind_input, x_wind, wind_high))[0])

    # 2. Применение 9 правил и агрегация
    aggregated_output = np.zeros_like(x_time)
    rules_applied = []

    def apply_rule(rule_num, condition_degree, consequent_mf):
        nonlocal aggregated_output
        deg = float(condition_degree)
        clipped = np.minimum(deg, consequent_mf)
        aggregated_output = np.maximum(aggregated_output, clipped)
        rules_applied.append((rule_num, deg))

    apply_rule(1, min(t_high, h_low), time_short)
    apply_rule(2, min(t_low, h_high), time_long)
    apply_rule(3, min(w_high, h_low), time_short)
    apply_rule(4, min(t_med, h_med), time_med)
    apply_rule(5, min(t_high, w_high), time_short)
    apply_rule(6, min(t_low, w_low), time_long)
    apply_rule(7, min(h_high, w_low), time_long)
    apply_rule(8, min(t_med, w_med), time_med)
    apply_rule(9, min(t_high, h_high), time_med)

    # 3. Дефаззификация методом центроида
    sum_agg = np.sum(aggregated_output)
    if sum_agg == 0:
        crisp_result = 6.0
    else:
        crisp_result = np.sum(x_time * aggregated_output) / sum_agg

    return crisp_result, aggregated_output, rules_applied