# utils.py
import heapq

# --- Hằng số ---
WIDTH, HEIGHT, SIZE = 24, 18, 25
CANVAS_WIDTH, CANVAS_HEIGHT = WIDTH * SIZE, HEIGHT * SIZE

MAP_EMPTY, MAP_WALL, MAP_START, MAP_DEST = 0, 1, 2, 3

COLOR_WALL, COLOR_START, COLOR_DEST = '#404040', '#33AA33', '#AA3333'
COLOR_PATH, COLOR_VISITED, COLOR_STEP = '#FFD700', '#AAAAFF', '#D3D3D3'
COLOR_GRID, COLOR_BACKGROUND = '#AAAAAA', '#A9A9A9'

# --- Classes ---
class Pnt:
    """Điểm cơ bản (x, y)."""
    def __init__(self, x=0, y=0):
        self.x = x
        self.y = y
    def __eq__(self, other):
        if not isinstance(other, Pnt): return NotImplemented
        return self.x == other.x and self.y == other.y
    def __hash__(self):
        return hash((self.x, self.y))
    def __repr__(self):
        return f"Pnt({self.x}, {self.y})"

class SPnt(Pnt):
    """Điểm cho Bidirectional Search."""
    def __init__(self, x=0, y=0, t=0):
        super().__init__(x, y)
        self.t = t

class PPnt(Pnt):
    """Điểm cho Priority Queue."""
    def __init__(self, x=0, y=0, p=0, q=0):
        super().__init__(x, y)
        self.p = p
        self.q = q
    def __lt__(self, other):
        return self.p < other.p

# 4 hướng di chuyển: Lên, Xuống, Trái, Phải
DRTS = [Pnt(0, -1), Pnt(0, 1), Pnt(-1, 0), Pnt(1, 0)]

