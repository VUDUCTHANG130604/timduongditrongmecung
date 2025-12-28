# algorithms_maze.py
import random
from collections import deque
from utils import *

def generate_dfs_rec_maze(width, height):
    # Tạo map mới toàn tường
    grid = [[MAP_WALL] * (width + 2) for _ in range(height + 2)]

    # Chọn điểm bắt đầu (lẻ)
    start_x = random.randrange(1, width + 1, 2)
    start_y = random.randrange(1, height + 1, 2)
    grid[start_y][start_x] = MAP_EMPTY

    def recursive_step(x, y):
        directions = DRTS[:]
        random.shuffle(directions)

        for d in directions:
            nx, ny = x + d.x * 2, y + d.y * 2
            if 1 <= nx <= width and 1 <= ny <= height:
                if grid[ny][nx] == MAP_WALL:
                    mx, my = x + d.x, y + d.y
                    grid[my][mx] = MAP_EMPTY
                    grid[ny][nx] = MAP_EMPTY
                    recursive_step(nx, ny)

    recursive_step(start_x, start_y)
    return grid


def generate_prim_maze(width, height):
    grid = [[MAP_WALL] * (width + 2) for _ in range(height + 2)]

    start_x = random.randint(1, width)
    start_y = random.randint(1, height)
    grid[start_y][start_x] = MAP_EMPTY

    frontier = []
    # Thêm tường lân cận vào frontier
    for d in DRTS:
        nx, ny = start_x + d.x, start_y + d.y
        if 1 <= nx <= width and 1 <= ny <= height:
            frontier.append(Pnt(nx, ny))
            grid[ny][nx] = -1  # Tường tạm

    while frontier:
        idx = random.randrange(len(frontier))
        wall = frontier.pop(idx)
        wx, wy = wall.x, wall.y

        passages = []
        for d in DRTS:
            nx, ny = wx + d.x, wy + d.y
            if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] == MAP_EMPTY:
                passages.append(Pnt(nx, ny))

        if len(passages) == 1:
            grid[wy][wx] = MAP_EMPTY
            for d in DRTS:
                nx, ny = wx + d.x, wy + d.y
                if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] == MAP_WALL:
                    frontier.append(Pnt(nx, ny))
                    grid[ny][nx] = -1

        if grid[wy][wx] == -1:
            grid[wy][wx] = MAP_WALL

    # Dọn dẹp tường tạm
    for y in range(1, height + 1):
        for x in range(1, width + 1):
            if grid[y][x] == -1: grid[y][x] = MAP_WALL

    return grid


def find_start_dest(grid, width, height):
    """Tìm vị trí Start (Góc trái trên) và Dest (Góc phải dưới) hợp lệ"""

    def find_empty(sx, sy):
        if grid[sy][sx] == MAP_EMPTY: return Pnt(sx, sy)
        q = deque([Pnt(sx, sy)])
        visited = {(sx, sy)}
        while q:
            p = q.popleft()
            if grid[p.y][p.x] == MAP_EMPTY: return p
            for d in DRTS:
                nx, ny = p.x + d.x, p.y + d.y
                if 1 <= nx <= width and 1 <= ny <= height and (nx, ny) not in visited:
                    visited.add((nx, ny))
                    q.append(Pnt(nx, ny))
        return None

    p_start = find_empty(1, 1)
    p_dest = find_empty(width, height)

    # Cập nhật grid
    if p_start: grid[p_start.y][p_start.x] = MAP_START
    if p_dest and p_dest != p_start: grid[p_dest.y][p_dest.x] = MAP_DEST

    return grid, p_start, p_dest