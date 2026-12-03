from maze_model import Coord, MazeStateSpace
from research_strategies import backward_search, hybrid_search
from search_strategies import astar, bfs, dfs
from visualization import visualize_maze


def main() -> None:
    # 0 — проходимая клетка, 1 — стена
    maze_grid = [
        [0, 0, 1, 0, 0, 0],
        [1, 0, 1, 0, 1, 0],
        [0, 0, 0, 0, 1, 0],
        [0, 1, 1, 1, 1, 0],
        [0, 0, 0, 0, 0, 0],
    ]
    start_pos: Coord = (0, 0)
    goal_pos: Coord = (4, 5)

    env = MazeStateSpace(maze_grid, start_pos, goal_pos)
    print(f"Начальное состояние S0: {env.start}")
    print(f"Целевое состояние SG:   {env.goal}")
    print(f"Цель достижима:         {env.is_reachable()}")

    experiments = [
        ("DFS (Поиск в глубину)", dfs(env)),
        ("BFS (Поиск в ширину)", bfs(env)),
        ("A* (Манхэттенская эвристика)", astar(env)),
        ("Обратный поиск (BFS от цели)", backward_search(env, strategy="bfs")),
        ("Смешанная стратегия (Правило + A*)", hybrid_search(env, direct_budget=2)),
    ]

    for title, res in experiments:
        print(f"\n=== {title} ===")
        print(
            f"Найдено: {res['found']} | Шагов: {res['steps']} | "
            f"Стоимость: {res['cost']} | Посещено узлов: {res['visited']} | "
            f"Время: {res['time_ms']:.4f} мс"
        )
        print("Последовательность состояний:", res["path"])

    # Визуализация графа переходов и оптимального пути (A*)
    best_result = astar(env)
    visualize_maze(env, path=best_result["path"], title="Лабиринт: граф переходов и путь A*")


if __name__ == "__main__":
    main()