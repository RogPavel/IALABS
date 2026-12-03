from typing import List, Optional, Tuple

import matplotlib.pyplot as plt

from maze_model import Coord, MazeStateSpace


def build_transition_graph(env: MazeStateSpace) -> Tuple[List[Coord], List[Tuple[Coord, Coord]]]:
    """Строит граф переходов: список вершин и направленных рёбер."""
    vertices: List[Coord] = []
    edges: List[Tuple[Coord, Coord]] = []
    for r in range(env.rows):
        for c in range(env.cols):
            u = (r, c)
            if env.is_valid_state(u):
                vertices.append(u)
                for _, v, _ in env.get_transitions(u):
                    edges.append((u, v))
    return vertices, edges


def visualize_maze(
    env: MazeStateSpace,
    path: Optional[List[Coord]] = None,
    title: str = "Граф переходов и найденный путь",
) -> None:
    """Отрисовывает сетку лабиринта, граф переходов и маршрут от старта к цели."""
    vertices, edges = build_transition_graph(env)
    fig, ax = plt.subplots(figsize=(6, 6))

    for r in range(env.rows):
        for c in range(env.cols):
            color = "#2b2d42" if env.grid[r][c] == 1 else "#f8f9fa"
            rect = plt.Rectangle((c - 0.5, r - 0.5), 1, 1, facecolor=color, edgecolor="#ced4da", lw=0.8)
            ax.add_patch(rect)

    for (r1, c1), (r2, c2) in edges:
        ax.plot([c1, c2], [r1, r2], color="#adb5bd", lw=1.0, alpha=0.7, zorder=1)

    v_cols = [c for _, c in vertices]
    v_rows = [r for r, _ in vertices]
    ax.scatter(v_cols, v_rows, s=25, color="#4ea8de", zorder=2, label="Состояния (вершины)")

    if path:
        p_cols = [c for _, c in path]
        p_rows = [r for r, _ in path]
        ax.plot(p_cols, p_rows, color="#e63946", lw=2.8, zorder=3, label="Найденный путь")

    ax.scatter([env.start[1]], [env.start[0]], s=90, color="#2a9d8f", marker="o", zorder=4, label="Старт S0")
    ax.scatter([env.goal[1]], [env.goal[0]], s=110, color="#ffb703", marker="*", zorder=5, label="Цель SG")

    ax.set_xlim(-0.5, env.cols - 0.5)
    ax.set_ylim(env.rows - 0.5, -0.5)
    ax.set_aspect("equal")
    ax.set_xticks(range(env.cols))
    ax.set_yticks(range(env.rows))
    ax.set_title(title)
    ax.legend(loc="upper right", fontsize=8)
    plt.tight_layout()
    plt.show()