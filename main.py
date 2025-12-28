import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import algorithms_path as algo_path
import algorithms_maze as algo_maze
from utils import *


class PathFinding(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Chương trình tìm đường đi trong mê cung")
        self.geometry("930x499")
        self.resizable(False, False)
        self.configure(bg=COLOR_BACKGROUND)

        # Map & trạng thái
        self.Map = [[MAP_EMPTY for _ in range(WIDTH + 2)] for _ in range(HEIGHT + 2)]
        self.pStart, self.pDest = Pnt(-1, -1), Pnt(-1, -1)
        self.hasStart = self.hasDest = False
        self.isFinding = False
        self.ListPath, self.ListAnim = [], []
        self.current_anim_step = 0
        self.animation_interval = 110

        # UI state
        self.draw_mode = tk.StringVar(value="Wall")
        self.algorithm_mode = tk.StringVar(value="AStar")
        self.display_type = tk.StringVar(value="Only Result")
        self.maze_algorithm = tk.StringVar(value="DFS Rec")

        self.create_widgets()
        self.Table_Paint()

    def create_widgets(self):
        # --- Canvas ---
        self.Table = tk.Canvas(self, bg="#F8F8F8", width=CANVAS_WIDTH, height=CANVAS_HEIGHT, relief=tk.RIDGE, bd=2)
        self.Table.place(x=20, y=24)
        self.Table.bind("<Button-1>", self.Table_MouseClick)
        self.Table.bind("<B1-Motion>", self.Table_MouseMove)

        # --- GroupBox Vẽ ---
        self.groupBoxDraw = tk.LabelFrame(self, text="Vẽ", font=("Segoe UI", 9, "bold"), padx=10, pady=5, bg="#E3F2FD",
                                          fg="#0D47A1")
        self.groupBoxDraw.place(x=632, y=18, width=140, height=130)
        for txt, val in [("Tường", "Wall"), ("Bắt đầu", "Start"), ("Đích", "Dest"), ("Xóa", "Clear")]:
            tk.Radiobutton(self.groupBoxDraw, text=txt, variable=self.draw_mode, value=val, bg="#E3F2FD").pack(
                anchor="w")

        # --- GroupBox Thuật Toán ---
        self.groupBoxAlgorithm = tk.LabelFrame(self, text="Thuật Toán", font=("Segoe UI", 9, "bold"), padx=10, pady=5,
                                               bg="#FFF3E0", fg="#E65100")
        self.groupBoxAlgorithm.place(x=632, y=150, width=140, height=170)
        for txt, val in [("DFS", "DFS"), ("BFS", "BFS"), ("DFS*", "DFSs"), ("BD - BFS", "BDBFS"), ("A*", "AStar")]:
            tk.Radiobutton(self.groupBoxAlgorithm, text=txt, variable=self.algorithm_mode, value=val,
                           bg="#FFF3E0").pack(anchor="w")

        # --- GroupBox Hiển Thị ---
        self.groupBoxType = tk.LabelFrame(self, text="Hiển Thị", font=("Segoe UI", 9, "bold"), padx=10, pady=5,
                                          bg="#E8F5E9", fg="#1B5E20")
        self.groupBoxType.place(x=632, y=330, width=140, height=110)
        for txt, val in [("Kết Quả", "Only Result"), ("Các Bước", "Include Steps"), ("Animation", "Animation")]:
            tk.Radiobutton(self.groupBoxType, text=txt, variable=self.display_type, value=val, bg="#E8F5E9").pack(
                anchor="w")

        # --- TrackBar ---
        self.trackBar = ttk.Scale(self, from_=0, to=4, orient=tk.HORIZONTAL, command=self.trackBar_Scroll)
        self.trackBar.set(2)
        self.trackBar.place(x=632, y=450, width=140)

        # --- GroupBox Mê Cung ---
        self.groupBoxMaze = tk.LabelFrame(self, text="Mê Cung", font=("Segoe UI", 9, "bold"), padx=5, pady=5,
                                          bg="#E8EAF6", fg="#3949AB")
        self.groupBoxMaze.place(x=780, y=18, width=140, height=100)
        self.cbMaze = ttk.Combobox(self.groupBoxMaze, textvariable=self.maze_algorithm, state="readonly", width=10,
                                   values=('DFS Rec', 'Randomized Prim'))
        self.cbMaze.current(0)
        self.cbMaze.place(x=10, y=5)
        tk.Button(self.groupBoxMaze, text="Tạo", width=12, bg="#7986CB", fg="white", command=self.btnMaze_Click).place(
            x=5, y=40)

        # --- Buttons ---
        btn_specs = [
            ("Tìm", self.btnFind_Click),
            ("Xóa Map", self.btnClear_Click),
            ("Nhập", self.btnImport_Click),
            ("Xuất", self.btnExport_Click),
            ("Dừng", self.btnStop_Click)
        ]
        for i, (txt, cmd) in enumerate(btn_specs):
            tk.Button(self, text=txt, width=12, height=2, bg="#1976D2", fg="white", command=cmd).place(x=780,
                                                                                                       y=125 + i * 55)

        # --- Steps Label ---
        tk.Label(self, text="Số Bước:", bg=COLOR_BACKGROUND).place(x=788, y=420)
        self.lbStepsNum = tk.Label(self, text="0", bg="white", fg="#D32F2F", relief=tk.SOLID, width=5)
        self.lbStepsNum.place(x=786, y=445, height=25)

    # --- Drawing Logic ---
    def Table_Paint(self):
        self.Table.delete("all")
        for y in range(1, HEIGHT + 1):
            for x in range(1, WIDTH + 1):
                val = self.Map[y][x]
                if val == MAP_WALL:
                    self.draw_cell(x, y, COLOR_WALL)
                elif val == MAP_START:
                    self.draw_cell(x, y, COLOR_START)
                elif val == MAP_DEST:
                    self.draw_cell(x, y, COLOR_DEST)
        self.draw_path()
        # Grid lines
        for i in range(WIDTH + 1): self.Table.create_line(i * SIZE, 0, i * SIZE, CANVAS_HEIGHT, fill=COLOR_GRID)
        for j in range(HEIGHT + 1): self.Table.create_line(0, j * SIZE, CANVAS_WIDTH, j * SIZE, fill=COLOR_GRID)

    def draw_cell(self, x, y, color, tag="cell"):
        x1, y1 = (x - 1) * SIZE + 1, (y - 1) * SIZE + 1
        self.Table.create_rectangle(x1, y1, x1 + SIZE - 1, y1 + SIZE - 1, fill=color, outline=COLOR_GRID, tags=tag)

    def draw_path(self):
        self.Table.delete("path_step")
        if self.display_type.get() == "Include Steps":
            for pnt in self.ListAnim:
                if self.Map[pnt.y][pnt.x] not in [MAP_START, MAP_DEST]:
                    self.draw_cell(pnt.x, pnt.y, COLOR_STEP)
        for pnt in self.ListPath:
            if self.Map[pnt.y][pnt.x] not in [MAP_START, MAP_DEST]:
                self.draw_cell(pnt.x, pnt.y, COLOR_PATH)

    # --- Algorithm Execution ---
    def btnFind_Click(self):
        self.run_algorithm()

    def run_algorithm(self):
        if not self.hasStart or not self.hasDest:
            messagebox.showerror("Lỗi", "Vui lòng đặt cả điểm Bắt đầu và điểm Đích.")
            return

        self.ListAnim.clear();
        self.ListPath.clear();
        self.lbStepsNum.config(text="0")
        self.Table_Paint()

        algo = self.algorithm_mode.get()
        found = False

        # Gọi hàm từ module algorithms_path
        if algo == "DFS":
            found, self.ListPath, self.ListAnim = algo_path.run_dfs(self.Map, self.pStart, self.pDest, WIDTH, HEIGHT)
        elif algo == "BFS":
            found, self.ListPath, self.ListAnim = algo_path.run_bfs(self.Map, self.pStart, self.pDest, WIDTH, HEIGHT)
        elif algo == "DFSs":
            found, self.ListPath, self.ListAnim = algo_path.run_dfss(self.Map, self.pStart, self.pDest, WIDTH, HEIGHT)
        elif algo == "BDBFS":
            found, self.ListPath, self.ListAnim = algo_path.run_bdbfs(self.Map, self.pStart, self.pDest, WIDTH, HEIGHT)
        elif algo == "AStar":
            found, self.ListPath, self.ListAnim = algo_path.run_astar(self.Map, self.pStart, self.pDest, WIDTH, HEIGHT)

        if not found:
            messagebox.showinfo("Kết quả", "Không tìm thấy đường đi!")
        else:
            if self.display_type.get() == "Animation":
                self.current_anim_step = 0;
                self.isFinding = True;
                self.tAnimation_Tick()
            else:
                self.lbStepsNum.config(text=str(len(self.ListAnim)))
                self.draw_path()

    def btnMaze_Click(self):
        if self.isFinding: return
        self.ListPath.clear();
        self.ListAnim.clear();
        self.lbStepsNum.config(text="0")

        algo = self.maze_algorithm.get()

        # Gọi hàm từ module algorithms_maze
        if algo == 'DFS Rec':
            self.Map = algo_maze.generate_dfs_rec_maze(WIDTH, HEIGHT)
        elif algo == 'Randomized Prim':
            self.Map = algo_maze.generate_prim_maze(WIDTH, HEIGHT)

        # Tìm lại điểm Start/Dest tự động
        self.Map, self.pStart, self.pDest = algo_maze.find_start_dest(self.Map, WIDTH, HEIGHT)

        self.hasStart = True if self.pStart else False
        self.hasDest = True if self.pDest else False
        self.Table_Paint()

    # --- Mouse & GUI Helpers ---
    def coord_to_grid(self, x, y):
        return x // SIZE + 1, y // SIZE + 1

    def tAnimation_Tick(self):
        if not self.isFinding: return
        if self.current_anim_step < len(self.ListAnim):
            pnt = self.ListAnim[self.current_anim_step]
            self.lbStepsNum.config(text=str(self.current_anim_step))
            if self.Map[pnt.y][pnt.x] not in [MAP_START, MAP_DEST]:
                self.draw_cell(pnt.x, pnt.y, COLOR_VISITED)
            self.current_anim_step += 1
            self.after(self.animation_interval, self.tAnimation_Tick)
        else:
            self.isFinding = False
            self.draw_path()

    def Table_MouseClick(self, event):
        if self.isFinding: return
        gx, gy = self.coord_to_grid(event.x, event.y)

        if 1 <= gx <= WIDTH and 1 <= gy <= HEIGHT:
            mode = self.draw_mode.get()

            # Xóa vị trí cũ nếu đặt Start/Dest mới
            if mode == "Start":
                if self.hasStart: self.Map[self.pStart.y][self.pStart.x] = MAP_EMPTY
                self.Map[gy][gx] = MAP_START
                self.pStart = Pnt(gx, gy)
                self.hasStart = True
            elif mode == "Dest":
                if self.hasDest: self.Map[self.pDest.y][self.pDest.x] = MAP_EMPTY
                self.Map[gy][gx] = MAP_DEST
                self.pDest = Pnt(gx, gy)
                self.hasDest = True
            elif mode == "Wall":
                self.Map[gy][gx] = MAP_WALL
                # Nếu đặt tường vào chỗ start/dest thì xóa cờ
                if (gx, gy) == (self.pStart.x, self.pStart.y): self.hasStart = False
                if (gx, gy) == (self.pDest.x, self.pDest.y): self.hasDest = False
            elif mode == "Clear":
                self.Map[gy][gx] = MAP_EMPTY
                if (gx, gy) == (self.pStart.x, self.pStart.y): self.hasStart = False
                if (gx, gy) == (self.pDest.x, self.pDest.y): self.hasDest = False

            self.Table_Paint()

    def Table_MouseMove(self, event):
        if self.isFinding: return
        if self.draw_mode.get() in ["Wall", "Clear"]:
            self.Table_MouseClick(event)

    def btnClear_Click(self):
        self.Map = [[MAP_EMPTY] * (WIDTH + 2) for _ in range(HEIGHT + 2)]
        self.hasStart = self.hasDest = False
        self.pStart, self.pDest = Pnt(-1, -1), Pnt(-1, -1)
        self.ListPath.clear();
        self.ListAnim.clear()
        self.lbStepsNum.config(text="0")
        self.Table_Paint()

    def btnStop_Click(self):
        self.isFinding = False
        self.ListAnim.clear();
        self.current_anim_step = 0
        self.Table_Paint()

    def btnImport_Click(self):
        file = filedialog.askopenfilename(filetypes=[("Text files", "*.txt")])
        if not file: return
        try:
            with open(file, "r") as f:
                lines = f.readlines()
            # Reset map
            self.hasStart = self.hasDest = False
            for y in range(1, HEIGHT + 1):
                row = list(map(int, lines[y - 1].split()))
                for x in range(1, WIDTH + 1):
                    self.Map[y][x] = row[x - 1]
                    if row[x - 1] == MAP_START:
                        self.pStart = Pnt(x, y);
                        self.hasStart = True
                    elif row[x - 1] == MAP_DEST:
                        self.pDest = Pnt(x, y);
                        self.hasDest = True
            self.ListPath.clear();
            self.ListAnim.clear()
            self.lbStepsNum.config(text="0")
            self.Table_Paint()
        except Exception as e:
            messagebox.showerror("Lỗi", "File map không hợp lệ!\n" + str(e))

    def btnExport_Click(self):
        file = filedialog.asksaveasfilename(defaultextension=".txt", filetypes=[("Text files", "*.txt")])
        if not file: return
        try:
            with open(file, "w") as f:
                for y in range(1, HEIGHT + 1):
                    line = " ".join(str(self.Map[y][x]) for x in range(1, WIDTH + 1))
                    f.write(line + "\n")
            messagebox.showinfo("Thông báo", "Xuất map thành công!")
        except Exception as e:
            messagebox.showerror("Lỗi", "Không thể lưu file!\n" + str(e))

    def trackBar_Scroll(self, val):
        v = float(val)
        self.animation_interval = int(200 / (v + 1))


if __name__ == "__main__":
    app = PathFinding()
    app.mainloop()