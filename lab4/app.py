import streamlit as st
from fuzzy_model import compute_drying_time
from ui_components import plot_membership_functions

st.set_page_config(
    page_title="Прогнозирование времени высыхания белья",
    page_icon="🧺",
    layout="wide"
)

st.markdown("""
    <style>
    .main-header { font-size: 26px; font-weight: 700; color: #2b5c8f; margin-bottom: 0px; }
    .sub-text { font-size: 14px; color: #555; margin-bottom: 20px; }
    </style>
""", unsafe_allow_html=True)

st.markdown('<p class="main-header">🧺 Интеллектуальная система оценки времени высыхания белья</p>',
            unsafe_allow_html=True)
st.markdown('<p class="sub-text">Лабораторная работа по нечеткой логике (алгоритм Мамдани, Вариант №3)</p>',
            unsafe_allow_html=True)

# Сайдбар с ползунками ввода (ветер расширен до 30.0 м/с)
st.sidebar.header("🎛️ Входные параметры")
st.sidebar.markdown("Настройте текущие погодные условия:")

temp_input = st.sidebar.slider("🌡️ Температура (°C)", -10.0, 40.0, 20.0, 0.5)
humidity_input = st.sidebar.slider("💧 Влажность (%)", 0.0, 100.0, 50.0, 1.0)
wind_input = st.sidebar.slider("🌬️ Скорость ветра (м/с)", 0.0, 30.0, 3.0, 0.2)

# Расчет модели
crisp_result, aggregated_output, rules_applied = compute_drying_time(temp_input, humidity_input, wind_input)

# Основной экран
col1, col2 = st.columns([1, 1.2])

with col1:
    st.markdown("### 📊 Итоговый результат")
    st.metric(label="Прогнозируемое время сушки", value=f"{crisp_result:.2f} ч.")

    if crisp_result < 3.0:
        st.success("⏱️ **Категория: Короткое время**\nБелье высохнет очень быстро (менее 3 часов).")
    elif crisp_result < 7.0:
        st.warning("⏱️ **Категория: Среднее время**\nСтандартные условия сушки (от 3 до 7 часов).")
    else:
        st.error("⏱️ **Категория: Длительное время**\nБелье будет сохнуть долго (более 7 часов).")

with col2:
    st.markdown("### 📜 Активность базы правил (Мамдани)")

    rule_descriptions = {
        1: "Если Т. высокая И Вл. низкая ➔ Короткое",
        2: "Если Т. низкая И Вл. высокая ➔ Длительное",
        3: "Если Ветер сильный И Вл. низкая ➔ Короткое",
        4: "Если Т. средняя И Вл. средняя ➔ Среднее",
        5: "Если Т. высокая И Ветер сильный ➔ Короткое",
        6: "Если Т. низкая И Ветер слабый ➔ Длительное",
        7: "Если Вл. высокая И Ветер слабый ➔ Длительное",
        8: "Если Т. средняя И Ветер умеренный ➔ Среднее",
        9: "Если Т. высокая И Вл. высокая ➔ Среднее"
    }

    # Выводим все правила и показываем их степень истинности
    for r_num, degree in rules_applied:
        if degree > 0.0:
            st.markdown(f"🔹 **Правило #{r_num}** (Сила: `{degree:.2f}`): *{rule_descriptions[r_num]}*")
        else:
            st.markdown(f"⚪ **Правило #{r_num}** (Сила: `0.00`): *{rule_descriptions[r_num]}*")

st.markdown("---")
st.markdown("### 📈 Визуализация нечеткого вывода")
plot_membership_functions(temp_input, humidity_input, wind_input, aggregated_output, crisp_result)