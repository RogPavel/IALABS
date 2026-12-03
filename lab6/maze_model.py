from collections import deque
from typing import Dict, List, Optional, Set, Tuple

Coord = Tuple[int, int]


class MazeStateSpace:
    """Модель пространства состояний задачи 'Лабиринт'."""

    MOVES: Dict[str, Tuple[int, int]] = {
        "UP": (-1, 0),
        "DOWN": (1, 0),
        "LEFT": (0, -1),
        "RIGHT": (0, 1),
    }

    def __init__(self, grid: List[List[int]], start: Coord, goal: Coord) -> None:
        self.grid = grid
        self.rows = len(grid)
        self.cols = len(grid[0]) if self.rows > 0 else 0
        self.start = start
        self.goal = goal

        if not self.is_valid_state(start) or not self.is_valid_state(goal):
            raise ValueError("Начальное или целевое состояние недопустимо (стена или вне сетки).")

    def is_valid_state(self, state: Coord) -> bool:
        """Проверяет, что состояние лежит в границах сетки и не является стеной."""
        r, c = state
        return 0 <= r < self.rows and 0 <= c < self.cols and self.grid[r][c] == 0

    def get_transitions(self, state: Coord) -> List[Tuple[str, Coord, int]]:
        """Генерирует допустимые переходы: (действие, новое_состояние, стоимость)."""
        r, c = state
        transitions: List[Tuple[str, Coord, int]] = []
        for action, (dr, dc) in self.MOVES.items():
            nxt = (r + dr, c + dc)
            if self.is_valid_state(nxt):
                transitions.append((action, nxt, self.step_cost(state, nxt)))
        return transitions

    def step_cost(self, current: Coord, nxt: Coord) -> int:
        """Стоимость перехода между соседними состояниями."""
        return 1

    def path_cost(self, path: List[Coord]) -> int:
        """Суммарная стоимость пути."""
        if len(path) <= 1:
            return 0
        return sum(self.step_cost(path[i], path[i + 1]) for i in range(len(path) - 1))

    def is_goal(self, state: Coord, target: Optional[Coord] = None) -> bool:
        """Проверка достижения целевого состояния."""
        return state == (target if target is not None else self.goal)

    def is_reachable(self) -> bool:
        """Проверка достижимости целевого состояния из начального."""
        queue: deque[Coord] = deque([self.start])
        visited: Set[Coord] = {self.start}

        while queue:
            curr = queue.popleft()
            if self.is_goal(curr):
                return True
            for _, nxt, _ in self.get_transitions(curr):
                if nxt not in visited:
                    visited.add(nxt)
                    queue.append(nxt)
        return False

    @staticmethod
    def reconstruct_path(parent: Dict[Coord, Optional[Coord]], end: Coord) -> List[Coord]:
        """Восстанавливает последовательность состояний по словарю предков."""
        path: List[Coord] = []
        curr: Optional[Coord] = end
        while curr is not None:
            path.append(curr)
            curr = parent[curr]
        path.reverse()
        return path