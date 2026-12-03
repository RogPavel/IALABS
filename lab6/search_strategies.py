import heapq
import time
from collections import deque
from typing import Callable, Dict, List, Optional, Set, Tuple

from maze_model import Coord, MazeStateSpace


def manhattan_heuristic(state: Coord, goal: Coord) -> int:
    """Допустимая и монотонная эвристика — манхэттенское расстояние."""
    return abs(state[0] - goal[0]) + abs(state[1] - goal[1])


def bfs(
    env: MazeStateSpace,
    start: Optional[Coord] = None,
    goal: Optional[Coord] = None,
) -> Dict:
    """Поиск в ширину (BFS)."""
    s0 = start if start is not None else env.start
    sg = goal if goal is not None else env.goal

    t0 = time.perf_counter()
    queue: deque[Coord] = deque([s0])
    visited: Set[Coord] = {s0}
    parent: Dict[Coord, Optional[Coord]] = {s0: None}
    visited_count = 0

    while queue:
        curr = queue.popleft()
        visited_count += 1

        if env.is_goal(curr, sg):
            elapsed_ms = (time.perf_counter() - t0) * 1000
            path = env.reconstruct_path(parent, curr)
            return {
                "found": True,
                "path": path,
                "steps": len(path) - 1,
                "cost": env.path_cost(path),
                "visited": visited_count,
                "time_ms": elapsed_ms,
            }

        for _, nxt, _ in env.get_transitions(curr):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = curr
                queue.append(nxt)

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {
        "found": False,
        "path": [],
        "steps": 0,
        "cost": 0,
        "visited": visited_count,
        "time_ms": elapsed_ms,
    }


def dfs(
    env: MazeStateSpace,
    start: Optional[Coord] = None,
    goal: Optional[Coord] = None,
) -> Dict:
    """Поиск в глубину (DFS)."""
    s0 = start if start is not None else env.start
    sg = goal if goal is not None else env.goal

    t0 = time.perf_counter()
    stack: List[Coord] = [s0]
    visited: Set[Coord] = {s0}
    parent: Dict[Coord, Optional[Coord]] = {s0: None}
    visited_count = 0

    while stack:
        curr = stack.pop()
        visited_count += 1

        if env.is_goal(curr, sg):
            elapsed_ms = (time.perf_counter() - t0) * 1000
            path = env.reconstruct_path(parent, curr)
            return {
                "found": True,
                "path": path,
                "steps": len(path) - 1,
                "cost": env.path_cost(path),
                "visited": visited_count,
                "time_ms": elapsed_ms,
            }

        for _, nxt, _ in reversed(env.get_transitions(curr)):
            if nxt not in visited:
                visited.add(nxt)
                parent[nxt] = curr
                stack.append(nxt)

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {
        "found": False,
        "path": [],
        "steps": 0,
        "cost": 0,
        "visited": visited_count,
        "time_ms": elapsed_ms,
    }


def astar(
    env: MazeStateSpace,
    start: Optional[Coord] = None,
    goal: Optional[Coord] = None,
    heuristic: Callable[[Coord, Coord], float] = manhattan_heuristic,
) -> Dict:
    """Эвристический поиск A*: f(n) = g(n) + h(n)."""
    s0 = start if start is not None else env.start
    sg = goal if goal is not None else env.goal

    t0 = time.perf_counter()
    open_heap: List[Tuple[float, int, Coord]] = []
    counter = 0
    heapq.heappush(open_heap, (heuristic(s0, sg), counter, s0))

    g_score: Dict[Coord, int] = {s0: 0}
    parent: Dict[Coord, Optional[Coord]] = {s0: None}
    closed: Set[Coord] = set()
    visited_count = 0

    while open_heap:
        _, _, curr = heapq.heappop(open_heap)
        if curr in closed:
            continue

        closed.add(curr)
        visited_count += 1

        if env.is_goal(curr, sg):
            elapsed_ms = (time.perf_counter() - t0) * 1000
            path = env.reconstruct_path(parent, curr)
            return {
                "found": True,
                "path": path,
                "steps": len(path) - 1,
                "cost": env.path_cost(path),
                "visited": visited_count,
                "time_ms": elapsed_ms,
            }

        for _, nxt, cost in env.get_transitions(curr):
            if nxt in closed:
                continue
            tentative_g = g_score[curr] + cost
            if tentative_g < g_score.get(nxt, float("inf")):
                parent[nxt] = curr
                g_score[nxt] = tentative_g
                counter += 1
                f_score = tentative_g + heuristic(nxt, sg)
                heapq.heappush(open_heap, (f_score, counter, nxt))

    elapsed_ms = (time.perf_counter() - t0) * 1000
    return {
        "found": False,
        "path": [],
        "steps": 0,
        "cost": 0,
        "visited": visited_count,
        "time_ms": elapsed_ms,
    }