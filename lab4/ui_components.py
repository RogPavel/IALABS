import matplotlib.pyplot as plt
import streamlit as st
from fuzzy_model import (
    x_temp, x_hum, x_wind, x_time,
    temp_low, temp_med, temp_high,
    hum_low, hum_med, hum_high,
    wind_low, wind_med, wind_high,
    time_short, time_med, time_long
)


def plot_membership_functions(temp_input, humidity_input, wind_input, aggregated_output, crisp_result):
    plt.style.use('seaborn-v0_8-whitegrid' if 'seaborn-v0_8-whitegrid' in plt.style.available else 'default')
    fig, axes = plt.subplots(2, 2, figsize=(14, 8))

    c_low, c_med, c_high = '#2b5c8f', '#2ca02c', '#d62728'

    # 1. Температура
    axes[0, 0].plot(x_temp, temp_low, color=c_low, linewidth=2, label='Низкая')
    axes[0, 0].plot(x_temp, temp_med, color=c_med, linewidth=2, label='Средняя')
    axes[0, 0].plot(x_temp, temp_high, color=c_high, linewidth=2, label='Высокая')
    axes[0, 0].axvline(temp_input, color='purple', linestyle='--', linewidth=2, label=f'Ввод: {temp_input}°C')
    axes[0, 0].set_title('Температура (°C)', fontsize=12, fontweight='bold')
    axes[0, 0].legend(loc='upper right', fontsize=9)

    # 2. Влажность
    axes[0, 1].plot(x_hum, hum_low, color=c_low, linewidth=2, label='Низкая')
    axes[0, 1].plot(x_hum, hum_med, color=c_med, linewidth=2, label='Средняя')
    axes[0, 1].plot(x_hum, hum_high, color=c_high, linewidth=2, label='Высокая')
    axes[0, 1].axvline(humidity_input, color='purple', linestyle='--', linewidth=2, label=f'Ввод: {humidity_input}%')
    axes[0, 1].set_title('Влажность (%)', fontsize=12, fontweight='bold')
    axes[0, 1].legend(loc='upper right', fontsize=9)

    # 3. Ветер
    axes[1, 0].plot(x_wind, wind_low, color=c_low, linewidth=2, label='Слабый')
    axes[1, 0].plot(x_wind, wind_med, color=c_med, linewidth=2, label='Умеренный')
    axes[1, 0].plot(x_wind, wind_high, color=c_high, linewidth=2, label='Сильный')
    axes[1, 0].axvline(wind_input, color='purple', linestyle='--', linewidth=2, label=f'Ввод: {wind_input} м/с')
    axes[1, 0].set_title('Скорость ветра (м/с)', fontsize=12, fontweight='bold')
    axes[1, 0].legend(loc='upper right', fontsize=9)

    # 4. Выход (Время)
    axes[1, 1].plot(x_time, time_short, color=c_low, linestyle='--', alpha=0.5, label='Короткое')
    axes[1, 1].plot(x_time, time_med, color=c_med, linestyle='--', alpha=0.5, label='Среднее')
    axes[1, 1].plot(x_time, time_long, color=c_high, linestyle='--', alpha=0.5, label='Длительное')

    axes[1, 1].fill_between(x_time, 0, aggregated_output, color='#ff7f0e', alpha=0.6, label='Агрегация (Мамдани)')
    axes[1, 1].axvline(crisp_result, color='purple', linewidth=2.5, label=f'Центроид: {crisp_result:.2f} ч')
    axes[1, 1].set_title('Время высыхания (Результат вывода)', fontsize=12, fontweight='bold')
    axes[1, 1].legend(loc='upper right', fontsize=9)

    for ax in axes.flat:
        ax.grid(True, linestyle=':', alpha=0.7)

    plt.tight_layout()
    st.pyplot(fig)