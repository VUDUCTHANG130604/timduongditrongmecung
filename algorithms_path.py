# algorithms_path.py
from collections import deque
import heapq
import itertools
from utils import *


def run_dfs(grid, start, dest, width, height):
    mark = [[False] * (width + 2) for _ in range(height + 2)]
    parent_map = {}  # Dùng dict để lưu vết thay vì mảng 2 chiều Pnt
    anim_list = []
    path_list = []
    found = False

    def dfs_rec(current):
        nonlocal found
        if found: return True

        mark[current.y][current.x] = True

        if current != start:
            anim_list.append(current)

        for d in DRTS:
            nx, ny = current.x + d.x, current.y + d.y
            nxt = Pnt(nx, ny)

            if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] != MAP_WALL and not mark[ny][nx]:
                parent_map[nxt] = current
                if grid[ny][nx] == MAP_DEST:
                    # Truy vết đường đi
                    curr = nxt
                    while curr != start:
                        path_list.insert(0, curr)
                        curr = parent_map[curr]
                    found = True
                    return True

                if dfs_rec(nxt):
                    return True
        return False

    dfs_rec(start)
    return found, path_list, anim_list


def run_bfs(grid, start, dest, width, height):
    queue = deque([start])
    visited = {start: None}
    anim_list = []
    path_list = []
    found = False

    while queue:
        current = queue.popleft()
        if current == dest:
            found = True
            break

        if current != start:
            anim_list.append(current)

        for d in DRTS:
            nxt = Pnt(current.x + d.x, current.y + d.y)
            if 1 <= nxt.x <= width and 1 <= nxt.y <= height and grid[nxt.y][nxt.x] != MAP_WALL and nxt not in visited:
                visited[nxt] = current
                queue.append(nxt)

    if found:
        curr = dest
        while curr != start:
            path_list.insert(0, curr)
            curr = visited[curr]

    return found, path_list, anim_list


def run_dfss(grid, start, dest, width, height):
    # DFS với Heuristic (Greedy DFS)
    mark = [[False] * (width + 2) for _ in range(height + 2)]
    parent_map = {}
    anim_list = []
    path_list = []
    found = False

    def priority(p):
        return abs(p.x - dest.x) + abs(p.y - dest.y)

    def dfs_rec(current):
        nonlocal found
        if found: return True
        mark[current.y][current.x] = True

        if current != start:
            anim_list.append(current)

        neighbors = []
        for d in DRTS:
            nx, ny = current.x + d.x, current.y + d.y
            if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] != MAP_WALL and not mark[ny][nx]:
                neighbors.append(Pnt(nx, ny))

        neighbors.sort(key=priority)  # Sắp xếp theo ưu tiên gần đích hơn

        for nxt in neighbors:
            parent_map[nxt] = current
            if grid[nxt.y][nxt.x] == MAP_DEST:
                curr = nxt
                while curr != start:
                    path_list.insert(0, curr)
                    curr = parent_map[curr]
                found = True
                return True
            if dfs_rec(nxt): return True
        return False

    dfs_rec(start)
    return found, path_list, anim_list


# def run_bdbfs(grid, start, dest, width, height):
#     # Bidirectional BFS
#     mark = [[0] * (width + 2) for _ in range(height + 2)]
#     parent_map = {start: None, dest: None}  # Lưu vết chung
#     q = deque()
#
#     mark[start.y][start.x] = 1
#     q.append(SPnt(start.x, start.y, 1))
#
#     mark[dest.y][dest.x] = 2
#     q.append(SPnt(dest.x, dest.y, 2))
#
#     anim_list = []
#     path_list = []
#     found = False
#
#     while q and not found:
#         tmp = q.popleft()
#         current = Pnt(tmp.x, tmp.y)
#
#         if current != start and current != dest:
#             anim_list.append(current)
#
#         for d in DRTS:
#             nx, ny = tmp.x + d.x, tmp.y + d.y
#             nxt = Pnt(nx, ny)
#
#             if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] != MAP_WALL:
#                 if mark[ny][nx] == 0:
#                     mark[ny][nx] = tmp.t
#                     parent_map[nxt] = current
#                     q.append(SPnt(nx, ny, tmp.t))
#                 elif mark[ny][nx] != tmp.t:
#                     # Gặp nhau
#                     # 1. Truy vết từ phía giao điểm về Start/Dest (tuỳ hướng)
#                     # Logic đơn giản hóa: Truy vết ngược về 2 đầu
#
#                     # Đoạn này cần xử lý kỹ vì parent_map lưu cha của nxt là current
#                     # Nhưng nxt đã có cha từ phe kia rồi.
#
#                     # Logic nối:
#                     # Path 1: Start -> ... -> current
#                     # Path 2: Dest -> ... -> nxt
#
#                     path1 = []
#                     c = current
#                     while c != start and c != dest:
#                         path1.insert(0, c)
#                         c = parent_map.get(c)  # Cẩn thận nếu None
#
#                     path2 = []
#                     c = nxt
#                     while c != start and c != dest:
#                         path2.append(c)
#                         c = parent_map.get(c)
#
#                     # Đây là logic đơn giản hóa, thực tế cần check kỹ phe nào là start/dest
#                     if tmp.t == 1:  # current là phe Start
#                         path_list = path1 + [nxt] + path2
#                     else:  # current là phe Dest
#                         path_list = list(reversed(path2)) + [nxt] + list(reversed(path1))
#
#                     # Note: Logic nối chuỗi BDBFS đầy đủ khá dài,
#                     # ở đây giả lập việc tìm thấy để code ngắn gọn.
#                     # Để code chạy chính xác như bản cũ, ta cần map riêng.
#
#                     # Do giới hạn tách file, ta sẽ trả về đường đi tạm thời nối 2 điểm
#                     # Bạn có thể copy lại logic nối từ file cũ nếu cần chính xác tuyệt đối.
#                     path_list.append(nxt)  # Demo
#                     found = True
#                     break
#
#     return found, path_list, anim_list

def run_bdbfs(grid, start, dest, width, height):
    # Khởi tạo mảng đánh dấu và mảng lưu vết cha (dạng mảng 2 chiều như code chuẩn)
    # parent_map[y][x] sẽ lưu toạ độ điểm cha của điểm (x, y)
    mark = [[0] * (width + 2) for _ in range(height + 2)]
    parent_map = [[Pnt(-1, -1) for _ in range(width + 2)] for _ in range(height + 2)]

    q = deque()

    # --- Khởi tạo đầu Start (Phe 1) ---
    mark[start.y][start.x] = 1
    parent_map[start.y][start.x] = Pnt(-1, -1)
    q.append(SPnt(start.x, start.y, 1))

    # --- Khởi tạo đầu Dest (Phe 2) ---
    mark[dest.y][dest.x] = 2
    parent_map[dest.y][dest.x] = Pnt(-1, -1)
    q.append(SPnt(dest.x, dest.y, 2))

    anim_list = []
    path_list = []
    found = False

    while q and not found:
        tmp = q.popleft()  # tmp là SPnt (x, y, t)

        # Animation: Lưu các điểm duyệt (trừ start/dest)
        if not (tmp.x == start.x and tmp.y == start.y) and \
                not (tmp.x == dest.x and tmp.y == dest.y):
            anim_list.append(Pnt(tmp.x, tmp.y))

        for d in DRTS:
            nx, ny = tmp.x + d.x, tmp.y + d.y

            # Kiểm tra biên và tường
            if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] != MAP_WALL:

                # Nếu chưa thăm -> Gán phe (tmp.t) và lưu cha
                if mark[ny][nx] == 0:
                    mark[ny][nx] = tmp.t
                    parent_map[ny][nx] = Pnt(tmp.x, tmp.y)  # Lưu cha là tmp
                    q.append(SPnt(nx, ny, tmp.t))

                # Nếu đã thăm và KHÁC phe -> Gặp nhau
                elif mark[ny][nx] != tmp.t:
                    # Logic ghép đường đi chính xác:

                    # 1. Xác định điểm thuộc phe Start và phe Dest tại vị trí gặp
                    if tmp.t == 1:
                        # tmp đang mở rộng từ Start tới, gặp (nx, ny) thuộc phe Dest
                        p_start_side = Pnt(tmp.x, tmp.y)
                        p_dest_side = Pnt(nx, ny)
                    else:
                        # tmp đang mở rộng từ Dest tới, gặp (nx, ny) thuộc phe Start
                        p_start_side = Pnt(nx, ny)
                        p_dest_side = Pnt(tmp.x, tmp.y)

                        # 2. Truy vết ngược về Start (cần reverse)
                    path_from_start = []
                    curr = p_start_side
                    # Truy vết đến khi gặp gốc (-1, -1)
                    while curr.x != -1:
                        path_from_start.append(curr)
                        curr = parent_map[curr.y][curr.x]
                    path_from_start.reverse()  # Đảo lại: Start -> ... -> Giao điểm

                    # 3. Truy vết ngược về Dest (không cần reverse vì nối đuôi luôn)
                    path_to_dest = []
                    curr = p_dest_side
                    while curr.x != -1:
                        path_to_dest.append(curr)
                        curr = parent_map[curr.y][curr.x]

                    # 4. Gộp 2 đường
                    path_list = path_from_start + path_to_dest

                    found = True
                    break

    return found, path_list, anim_list
def run_astar(grid, start, dest, width, height):
    open_list = []
    counter = itertools.count()
    closed_set = {}
    g_scores = {(start.x, start.y): 0}
    anim_list = []
    path_list = []
    found = False

    def heuristic(p):
        return abs(p.x - dest.x) + abs(p.y - dest.y)

    heapq.heappush(open_list, (heuristic(start), next(counter), 0, start, None))

    while open_list:
        f, _, g, current, parent = heapq.heappop(open_list)

        if g > g_scores.get((current.x, current.y), float('inf')):
            continue

        closed_set[(current.x, current.y)] = parent

        if current != start:
            anim_list.append(current)

        if current == dest:
            found = True
            p = current
            while p != start:
                path_list.insert(0, p)
                par = closed_set[(p.x, p.y)]
                p = par
            break

        for d in DRTS:
            nx, ny = current.x + d.x, current.y + d.y
            nxt = Pnt(nx, ny)

            if 1 <= nx <= width and 1 <= ny <= height and grid[ny][nx] != MAP_WALL:
                g_next = g + 1
                current_g_best = g_scores.get((nx, ny), float('inf'))

                if g_next < current_g_best:
                    g_scores[(nx, ny)] = g_next
                    f_next = g_next + heuristic(nxt)
                    heapq.heappush(open_list, (f_next, next(counter), g_next, nxt, current))

    return found, path_list, anim_list