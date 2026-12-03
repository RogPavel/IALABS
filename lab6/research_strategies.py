import time
from typing import Dict, List, Set

from maze_model import Coord, MazeStateSpace
from search_strategies import astar, bfs, dfs, manhattan_heuristic


def backward_search(env: MazeStateSpace, strategy: str = "bfs") -> Dict:
    """Обратный поиск: от целевого состояния SG к начальному S0 с разворотом пути."""
    if strategy == "astar":
        res = astar(env, start=env.goal, goal=env.start)
    elif strategy == "dfs":
        res = dfs(env, start=env.goal, goal=env.start)
    else:
        res = bfs(env, start=env.goal, goal=env.start)

    if res["found"]:
        res["path"] = list(reversed(res["path"]))
    return res


def hybrid_search(env: MazeStateSpace, direct_budget: int = 2) -> Dict:
    """
    Смешанная стратегия:
    1) Применяет прямое правило выбора соседа, строго уменьшающего h(s, goal),
       на заданное число шагов `direct_budget` или до упирания в тупик.
    2) Достраивает маршрут на оставшемся подпространстве алгоритмом A*.
    """
    t0 = time.perf_counter()
    curr = env.start
    prefix_path: List[Coord] = [curr]
    visited_local: Set[Coord] = {curr}
    visited_total = 0

    for _ in range(direct_budget):
        if curr == env.goal:
            break
        visited_total += 1
        curr_h = manhattan_heuristic(curr, env.goal)
        candidates = [
            nxt
            for _, nxt, _ in env.get_transitions(curr)
            if nxt not in visited_local and manhattan_heuristic(nxt, env.goal) < curr_h
        ]
        if not candidates:
            break
        best_nxt = min(candidates, key=lambda x: manhattan_heuristic(x, env.goal))
        curr = best_nxt
        prefix_path.append(curr)
        visited_local.add(curr)

    suffix_res = astar(env, start=curr, goal=env.goal)
    elapsed_ms = (time.perf_counter() - t0) * 1000

    if not suffix_res["found"]:
        return {
            "found": False,
            "path": [],
            "steps": 0,
            "cost": 0,
            "visited": visited_total + suffix_res["visited"],
            "time_ms": elapsed_ms,
        }

    full_path = prefix_path + suffix_res["path"][1:]
    return {
        "found": True,
        "path": full_path,
        "steps": len(full_path) - 1,
        "cost": env.path_cost(full_path),
        "visited": visited_total + suffix_res["visited"],
        "time_ms": elapsed_ms,
    }