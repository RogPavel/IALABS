import math
import random


def fitness_func(b, L=4):
    """Декодирование хромосомы и вычисление целевой функции."""
    x = b / (2 ** L - 1)
    fitness = x * math.log(x + 1) + 1
    return fitness, x


def run_genetic_algorithm(N=4, L=4, pc=0.8, pm=0.05, G=30, seed=42):
    random.seed(seed)

    # 1. Инициализация популяции
    population = [''.join(random.choice('01') for _ in range(L)) for _ in range(N)]

    stats = []

    for gen in range(1, G + 1):
        print(f"\n==================== ПОКОЛЕНИЕ {gen} ====================")

        fits = []
        xs = []
        print("Популяция:")
        for i, ind in enumerate(population, 1):
            b = int(ind, 2)
            fit, x = fitness_func(b, L)
            fits.append(fit)
            xs.append(x)
            print(f"  {i}. Хромосома: {ind} | Десятичное значение: {b:2d} | x: {x:.4f} | fitness: {fit:.4f}")

        max_fit = max(fits)
        min_fit = min(fits)
        avg_fit = sum(fits) / N
        stats.append((gen, min_fit, avg_fit, max_fit))

        print(f"\nСтатистика поколения:")
        print(f"  - Максимальный fitness: {max_fit:.4f}")
        print(f"  - Минимальный fitness: {min_fit:.4f}")
        print(f"  - Средний fitness: {avg_fit:.4f}")

        if gen == G:
            break

        # 2. Селекция (рулеточный метод)
        total_fit = sum(fits)
        probs = [f / total_fit for f in fits] if total_fit > 0 else [1.0 / N] * N

        def select_parent():
            r = random.random()
            cum = 0.0
            for idx, p in enumerate(probs):
                cum += p
                if r <= cum:
                    return idx
            return N - 1

        new_population = []
        print("\nСелекция и кроссовер:")
        while len(new_population) < N:
            p1_idx = select_parent()
            p2_idx = select_parent()
            parent1 = population[p1_idx]
            parent2 = population[p2_idx]

            print(f"  - Родитель 1: особь №{p1_idx + 1} ({parent1})")
            print(f"  - Родитель 2: особь №{p2_idx + 1} ({parent2})")

            # 3. Кроссовер
            if random.random() < pc and L > 1:
                cross_point = random.randint(1, L - 1)
                child1 = parent1[:cross_point] + parent2[cross_point:]
                child2 = parent2[:cross_point] + parent1[cross_point:]
                print(f"  - Кроссовер выполнен: да | Точка кроссовера: {cross_point}")
                print(f"  - Потомки: {child1} и {child2}")
            else:
                child1, child2 = parent1, parent2
                print(f"  - Кроссовер выполнен: нет")

            # 4. Мутация
            mutated_children = []
            for child_idx, child in enumerate([child1, child2], 1):
                child_list = list(child)
                mutated = False
                for bit_i in range(L):
                    if random.random() < pm:
                        old_bit = child_list[bit_i]
                        new_bit = '1' if old_bit == '0' else '0'
                        child_list[bit_i] = new_bit
                        mutated = True
                        print(f"  - Мутация в потомке {child_idx}, бит {bit_i + 1} изменен с {old_bit} на {new_bit}")
                mutated_children.append(''.join(child_list))

            new_population.extend(mutated_children)

        population = new_population[:N]

    # Итоговый поиск лучшей особи
    final_fits = [fitness_func(int(ind, 2), L)[0] for ind in population]
    best_idx = final_fits.index(max(final_fits))
    best_chrom = population[best_idx]
    best_b = int(best_chrom, 2)
    best_x = best_b / (2 ** L - 1)
    best_f = final_fits[best_idx]

    print(f"\n================ ИТОГИ ЭКСПЕРИМЕНТА ================")
    print(f"Лучшая хромосома: {best_chrom}")
    print(f"Десятичное значение: {best_b}")
    print(f"Найденное значение x*: {best_x:.4f}")
    print(f"Значение целевой функции f(x*): {best_f:.4f}")

    return stats, best_chrom, best_x, best_f


if __name__ == "__main__":
    print("--- Запуск Эксперимента 1 (N=4, L=4, pc=0.8, pm=0.05, G=30) ---")
    run_genetic_algorithm(N=4, L=4, pc=0.8, pm=0.05, G=30, seed=42)