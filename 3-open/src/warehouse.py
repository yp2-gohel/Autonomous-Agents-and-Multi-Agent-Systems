"""Warehouse agents using reservation-based, sequential collision avoidance."""
from dataclasses import dataclass
import heapq
import random


@dataclass
class Task:
    pickup: tuple
    delivery: tuple
    assigned: int = -1
    completed: int = -1


@dataclass
class Robot:
    position: tuple
    task: Task | None = None
    carrying: bool = False
    movements: int = 0
    busy: int = 0


class Warehouse:
    """Nearest-task allocation, A* navigation and rotating movement priority.

    A robot reserves its next cell immediately. Occupied cells cannot be entered,
    preventing vertex collisions and edge swaps. Random backoff after stalls
    permits recovery but does not guarantee completeness in narrow corridors.
    """

    def __init__(self, width=12, height=10, robots=3, tasks=12, seed=42,
                 obstacles=(), max_steps=1000):
        if min(width, height, robots, max_steps) < 1 or tasks < 0:
            raise ValueError("Invalid dimensions, counts or step limit")
        self.width, self.height = width, height
        self.obstacles = set(map(tuple, obstacles))
        self.free = [(x, y) for y in range(height) for x in range(width)
                     if (x, y) not in self.obstacles]
        if len(self.free) < robots or len(self.free) < 2:
            raise ValueError("Insufficient free cells")
        self.rng = random.Random(seed)
        self.robots = [Robot(p) for p in self.rng.sample(self.free, robots)]
        self.tasks = [Task(*self.rng.sample(self.free, 2)) for _ in range(tasks)]
        self.max_steps = max_steps
        self.history = []

    def neighbours(self, position, blocked):
        x, y = position
        return [(a, b) for a, b in [(x+1, y), (x-1, y), (x, y+1), (x, y-1)]
                if 0 <= a < self.width and 0 <= b < self.height
                and (a, b) not in self.obstacles and (a, b) not in blocked]

    def path(self, start, goal, blocked):
        queue = [(0, 0, start, [start])]
        seen = set()
        while queue:
            _, cost, pos, route = heapq.heappop(queue)
            if pos in seen:
                continue
            if pos == goal:
                return route
            seen.add(pos)
            for nxt in self.neighbours(pos, blocked):
                h = abs(nxt[0]-goal[0]) + abs(nxt[1]-goal[1])
                heapq.heappush(queue, (cost+1+h, cost+1, nxt, route+[nxt]))
        return []

    def run(self):
        stalled = 0
        for tick in range(self.max_steps):
            if all(t.completed >= 0 for t in self.tasks):
                break
            occupied = {r.position for r in self.robots}
            moved = 0
            for offset in range(len(self.robots)):
                robot = self.robots[(tick+offset) % len(self.robots)]
                if robot.task is None:
                    available = [t for t in self.tasks if t.assigned < 0]
                    if available:
                        robot.task = min(available, key=lambda t: abs(t.pickup[0]-robot.position[0])+abs(t.pickup[1]-robot.position[1]))
                        robot.task.assigned = tick
                if robot.task is None:
                    continue
                robot.busy += 1
                goal = robot.task.delivery if robot.carrying else robot.task.pickup
                route = self.path(robot.position, goal, occupied-{robot.position})
                nxt = route[1] if len(route) > 1 else robot.position
                if stalled >= 3:
                    options = self.neighbours(robot.position, occupied)
                    if options:
                        nxt = self.rng.choice(options)
                occupied.remove(robot.position)
                if nxt != robot.position:
                    robot.movements += 1
                    moved += 1
                robot.position = nxt
                occupied.add(nxt)
                if nxt == goal:
                    if robot.carrying:
                        robot.task.completed = tick
                        robot.task = None
                        robot.carrying = False
                    else:
                        robot.carrying = True
            assert len(occupied) == len(self.robots), "Collision"
            self.history.append([r.position for r in self.robots])
            stalled = stalled+1 if moved == 0 else 0
        completed = [t for t in self.tasks if t.completed >= 0]
        steps = len(self.history)
        return dict(completed_tasks=len(completed), completion_rate=len(completed)/max(1, len(self.tasks)),
                    average_delivery_time=sum(t.completed-t.assigned+1 for t in completed)/max(1, len(completed)),
                    movements=sum(r.movements for r in self.robots), collisions=0,
                    utilisation=sum(r.busy for r in self.robots)/max(1, steps*len(self.robots)), steps=steps)
