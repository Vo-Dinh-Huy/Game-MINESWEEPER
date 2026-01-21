# File: minesweeper_GUI.py
# --- GHI CHÚ CHUNG ---
# File này phụ trách Giao Diện Người Dùng (GUI) sử dụng thư viện Tkinter.
# Nó gọi các hàm xử lý logic từ file 'minesweeper.py' (import as logic).

import tkinter as tk
import tkinter.messagebox 
import minesweeper as logic  # File logic cốt lõi (tạo mìn, thuật toán loang)
import time
import random
import os
import json 

# Xử lý âm thanh 
try:
    import winsound
except ImportError:
    winsound = None

# =============================================================================
# PHẦN 1: CẤU HÌNH GIAO DIỆN (MÀU SẮC, THEME)
# =============================================================================

# Bảng màu cho các chủ đề (Theme) khác nhau
THEMES = {
    "retro": { # Chủ đề mặc định (Vàng cổ điển)
        "bg_main": "#D38E34", "bg_tile": "#EBC17E", "bg_revealed": "#F3D9A6",
        "bg_active": "#C27F2B", "fg_text": "#3E2723", "fg_flag": "#D32F2F",
        "bg_mine_hit": "#FF4500", "fg_mine": "black"
    },
    "red": { # Chủ đề đỏ (Hỏa diệm sơn)
        "bg_main": "#C62828", "bg_tile": "#EF9A9A", "bg_revealed": "#FFEBEE",
        "bg_active": "#E57373", "fg_text": "#B71C1C", "fg_flag": "#FFFF00",
        "bg_mine_hit": "#FF5252", "fg_mine": "black"
    },
    "blue": { # Chủ đề xanh (Mây trời)
        "bg_main": "#42A5F5", "bg_tile": "#BBDEFB", "bg_revealed": "#E3F2FD",
        "bg_active": "#64B5F6", "fg_text": "#0D47A1", "fg_flag": "#FF1744",
        "bg_mine_hit": "#1E88E5", "fg_mine": "black"
    },
    "pink": { # Chủ đề hồng (Sakura)
        "bg_main": "#EC407A", "bg_tile": "#F8BBD0", "bg_revealed": "#FCE4EC",
        "bg_active": "#F48FB1", "fg_text": "#880E4F", "fg_flag": "#C51162",
        "bg_mine_hit": "#D81B60", "fg_mine": "black"
    }
}

# Khởi tạo theme mặc định và màu số
THEME = THEMES["retro"].copy()
NUMBER_COLORS = [None, 'blue', 'green', 'red', 'dark blue', 'brown', 'cyan', 'black', 'grey']
HIGHSCORE_FILE = "highscores.json" # Tên file lưu điểm cao

# =============================================================================
# PHẦN 2: CLASS CHÍNH (QUẢN LÝ CỬA SỔ GAME)
# =============================================================================
class MinesweeperGUI:
    def __init__(self, root):
        # --- Cài đặt cửa sổ chính ---
        self.root = root
        self.root.title("Dò Mìn (Minesweeper)")
        self.root.resizable(False, False) # Không cho thay đổi kích thước thủ công
        self.root.config(bg=THEME["bg_main"])
        self.root.minsize(width=380, height=500) 

        # --- Thông số mặc định (Độ khó Dễ) ---
        self.width = 9          # Số cột
        self.height = 9         # Số dòng
        self.num_mines = 10     # Số mìn
        self.current_difficulty = "easy" 
        self.high_scores = self.load_high_scores() # Tải điểm cao từ file

        # --- Các biến trạng thái game ---
        self.solution_board = None # Bảng chứa vị trí mìn (ẩn)
        self.visible_board = None  # Bảng trạng thái hiển thị (ẩn/hiện/cờ)
        self.first_click = True    # Để đảm bảo click đầu không trúng mìn
        self.game_over = False     
        self.flags_placed = 0      # Số cờ đã cắm
        self.seconds_elapsed = 0   # Thời gian chơi
        self.timer_job = None      # Biến để quản lý đồng hồ đếm giờ
        
        # --- Các biến Panel (Cửa sổ phụ) ---
        # Khởi tạo là None, khi nào cần hiện mới gán giá trị
        self.settings_panel = None
        self.help_panel = None
        self.game_over_panel = None
        self.hint_confirm_panel = None
        self.highscore_panel = None     
        self.name_input_panel = None    
        self.theme_panel = None        
        self.donate_panel = None
        self.qr_image = None

        # --- TẠO THANH CÔNG CỤ (HEADER) ---
        self.stats_frame = tk.Frame(self.root, bg=THEME["bg_main"], height=50)
        self.stats_frame.pack(fill="x", pady=(5, 0)) 
        self.stats_frame.pack_propagate(False)

        # Nút bên trái: Gợi ý & Bảng vàng
        self.left_btn_frame = tk.Frame(self.stats_frame, bg=THEME["bg_main"])
        self.left_btn_frame.pack(side="left", padx=5)
        self.hint_btn = tk.Button(self.left_btn_frame, text="💡", font=("Arial", 12, "bold"), bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"], bd=3, relief="raised", width=2, command=self.give_hint)
        self.hint_btn.pack(side="left", padx=2)
        self.trophy_btn = tk.Button(self.left_btn_frame, text="🏆", font=("Arial", 12, "bold"), bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"], bd=3, relief="raised", width=2, command=self.show_highscore_panel)
        self.trophy_btn.pack(side="left", padx=2)

        # Nút bên phải: Cài đặt & Đổi theme
        self.right_btn_frame = tk.Frame(self.stats_frame, bg=THEME["bg_main"])
        self.right_btn_frame.pack(side="right", padx=5)
        self.settings_btn = tk.Button(self.right_btn_frame, text="⚙️", font=("Arial", 12, "bold"), bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"], bd=3, relief="raised", width=2, command=self.show_settings_panel)
        self.settings_btn.pack(side="right", padx=2)
        self.theme_btn = tk.Button(self.right_btn_frame, text="❤️", font=("Arial", 12, "bold"), bg="#FFB6C1", activebackground="#FF69B4", fg="#8B0000", bd=3, relief="raised", width=2, command=self.show_theme_panel)
        self.theme_btn.pack(side="right", padx=2)

        # Khu vực giữa: Đồng hồ & Đếm mìn & Mặt cười
        self.stats_container = tk.Frame(self.stats_frame, bg=THEME["bg_main"])
        self.stats_container.place(relx=0.5, rely=0.5, anchor="center")
        
        # Đồng hồ đếm mìn còn lại
        self.mine_counter_label = tk.Label(self.stats_container, text=f"{self.num_mines:03}", font=("Courier New", 18, "bold"), bg="black", fg="red", width=4, bd=2, relief="sunken")
        self.mine_counter_label.pack(side="left", padx=5)
        
        # Nút mặt cười (Reset game)
        self.reset_btn = tk.Button(self.stats_container, text="🙂", font=("Arial", 16), bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"], bd=3, relief="raised", command=self.reset_game)
        self.reset_btn.pack(side="left", padx=5)
        
        # Đồng hồ thời gian
        self.timer_label = tk.Label(self.stats_container, text="000", font=("Courier New", 18, "bold"), bg="black", fg="red", width=4, bd=2, relief="sunken")
        self.timer_label.pack(side="left", padx=5)

        # Phím tắt F2 để chơi lại
        self.root.bind('<F2>', lambda event: self.reset_game())

        # Khung chứa bàn cờ chính
        self.game_frame = tk.Frame(self.root, bg=THEME["bg_main"], bd=5, relief="sunken")
        self.game_frame.pack(padx=10, pady=10)

        self.buttons = []
        self.current_font_size = 14 
        self.create_grid() # Bắt đầu vẽ bàn cờ

    # =========================================================================
    # PHẦN 3: QUẢN LÝ CỬA SỔ PHỤ (PANELS)
    # =========================================================================
    def close_all_panels(self):
        """Đóng tất cả các cửa sổ con đang mở để tránh chồng chéo."""
        panels = [self.settings_panel, self.help_panel, self.game_over_panel, self.hint_confirm_panel, self.highscore_panel, self.name_input_panel, self.theme_panel, self.donate_panel]
        for p in panels:
            if p: p.destroy()
        self.settings_panel = None
        self.help_panel = None
        self.game_over_panel = None
        self.hint_confirm_panel = None
        self.highscore_panel = None
        self.name_input_panel = None
        self.theme_panel = None
        self.donate_panel = None

    # =========================================================================
    # PHẦN 4: HỆ THỐNG LƯU ĐIỂM CAO (HIGHSCORE) - JSON
    # =========================================================================
    def load_high_scores(self):
        """Đọc file highscores.json, nếu lỗi thì trả về mặc định."""
        default_scores = {"easy": [], "medium": [], "hard": [], "expert": []}
        if os.path.exists(HIGHSCORE_FILE):
            try:
                with open(HIGHSCORE_FILE, "r") as f: return json.load(f)
            except: return default_scores
        return default_scores

    def save_high_scores(self):
        """Ghi dữ liệu điểm cao vào file json."""
        with open(HIGHSCORE_FILE, "w") as f: json.dump(self.high_scores, f)

    def check_new_record(self):
        """Kiểm tra xem thời gian hiện tại có lọt vào Top 10 không."""
        scores = self.high_scores.get(self.current_difficulty, [])
        if len(scores) < 10 or self.seconds_elapsed < scores[-1][1]: return True
        return False

    def add_record(self, name):
        """Thêm kỷ lục mới và sắp xếp lại danh sách."""
        scores = self.high_scores[self.current_difficulty]
        scores.append([name, self.seconds_elapsed])
        scores.sort(key=lambda x: x[1]) # Sắp xếp theo thời gian tăng dần
        self.high_scores[self.current_difficulty] = scores[:10] # Chỉ lấy Top 10
        self.save_high_scores()

    def show_name_input_panel(self):
        """Hiện bảng nhập tên khi phá kỷ lục."""
        self.close_all_panels()
        self.name_input_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.name_input_panel.place(relx=0.5, rely=0.5, anchor="center", width=300, height=220)
        # Các Label và Entry nhập tên...
        tk.Label(self.name_input_panel, text="KỶ LỤC MỚI! 🎉", font=("Arial", 16, "bold"), bg=THEME["bg_revealed"], fg="#D32F2F").pack(pady=15)
        tk.Label(self.name_input_panel, text=f"Thời gian: {self.seconds_elapsed}s", font=("Arial", 12), bg=THEME["bg_revealed"]).pack()
        tk.Label(self.name_input_panel, text="Nhập tên của bạn:", font=("Arial", 10), bg=THEME["bg_revealed"]).pack(pady=(10, 5))
        self.name_entry = tk.Entry(self.name_input_panel, font=("Arial", 12), justify="center")
        self.name_entry.pack(pady=5)
        self.name_entry.focus()
        tk.Button(self.name_input_panel, text="Lưu Danh Hiệu", font=("Arial", 10, "bold"), bg="#98fb98", bd=2, relief="raised", width=20, command=self.submit_name).pack(pady=15)

    def submit_name(self):
        """Xử lý khi người dùng ấn nút Lưu tên."""
        name = self.name_entry.get().strip()
        if not name: name = "Unknown"
        name = name[:25] # Giới hạn tên 25 ký tự
        self.add_record(name)
        if self.name_input_panel: self.name_input_panel.destroy(); self.name_input_panel = None
        self.show_highscore_panel() # Chuyển sang xem bảng vàng

    def show_highscore_panel(self):
        """Hiển thị bảng xếp hạng."""
        self.close_all_panels()
        self.highscore_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.highscore_panel.place(relx=0.5, rely=0.5, anchor="center", width=360, height=420)
        
        tk.Label(self.highscore_panel, text="🏆 BẢNG VÀNG 🏆", font=("Arial", 14, "bold"), bg=THEME["bg_revealed"], fg="#FF8C00").pack(pady=5)
        btn_frame = tk.Frame(self.highscore_panel, bg=THEME["bg_revealed"])
        btn_frame.pack(fill="x", padx=10)
        
        # Hàm con để vẽ lại bảng khi chọn tab Dễ/Vừa/Khó
        def render_table(difficulty):
            for widget in content_frame.winfo_children(): widget.destroy()
            scores = self.high_scores.get(difficulty, [])
            tk.Label(content_frame, text=f"--- {difficulty.upper()} ---", font=("Arial", 11, "bold"), bg="white").pack(pady=2)
            if not scores: tk.Label(content_frame, text="(Chưa có dữ liệu)", bg="white").pack(pady=20)
            else:
                for idx, (name, time_val) in enumerate(scores):
                    row_color = "#FFD700" if idx == 0 else "white" # Top 1 màu vàng
                    row = tk.Frame(content_frame, bg=row_color)
                    row.pack(fill="x", pady=1, padx=5)
                    tk.Label(row, text=f"#{idx+1}", width=3, font=("Arial", 9, "bold"), bg=row_color).pack(side="left")
                    tk.Label(row, text=f"{name}", width=22, anchor="w", font=("Arial", 9), bg=row_color).pack(side="left")
                    tk.Label(row, text=f"{time_val}s", width=5, anchor="e", font=("Arial", 9, "bold"), bg=row_color).pack(side="right")
        
        # Các nút chuyển tab độ khó
        tk.Button(btn_frame, text="Dễ", width=5, bg="#98fb98", command=lambda: render_table("easy")).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Vừa", width=5, bg="#87cefa", command=lambda: render_table("medium")).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Khó", width=5, bg="#ffb6c1", command=lambda: render_table("hard")).pack(side="left", padx=2)
        tk.Button(btn_frame, text="Cực", width=5, bg="#D8BFD8", command=lambda: render_table("expert")).pack(side="left", padx=2)
        
        content_frame = tk.Frame(self.highscore_panel, bg="white", bd=2, relief="sunken")
        content_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        render_table(self.current_difficulty) # Mặc định hiện độ khó hiện tại
        tk.Button(self.highscore_panel, text="Đóng", font=("Arial", 10), command=self.close_all_panels).pack(pady=5)

    # =========================================================================
    # PHẦN 5: HIỆU ỨNG HÌNH ẢNH & ÂM THANH
    # =========================================================================
    def reveal_all_mines(self):
        """Hiện tất cả mìn khi thua cuộc."""
        for r in range(self.height):
            for c in range(self.width):
                if self.solution_board[r][c] == logic.MINE_VALUE:
                    self.visible_board[r][c] = 'revealed'
        self.update_gui()

    def shake_window(self):
        """Hiệu ứng rung cửa sổ khi nổ mìn."""
        ox, oy = self.root.winfo_x(), self.root.winfo_y()
        for _ in range(15): 
            self.root.geometry(f"+{ox + random.randint(-10, 10)}+{oy + random.randint(-10, 10)}")
            self.root.update()
            time.sleep(0.02)
        self.root.geometry(f"+{ox}+{oy}")

    def play_sound(self, filename):
        """Phát âm thanh không đồng bộ (Async)."""
        if winsound and os.path.exists(filename):
            winsound.PlaySound(filename, winsound.SND_FILENAME | winsound.SND_ASYNC)
    def play_explosion_sound(self): self.play_sound("boom.wav")
    def play_win_sound(self): self.play_sound("win.wav")

    # =========================================================================
    # PHẦN 6: CHỨC NĂNG THEME, GỢI Ý, CÀI ĐẶT
    # =========================================================================
    def apply_theme(self, theme_key):
        """Áp dụng bộ màu mới cho toàn bộ giao diện."""
        global THEME
        THEME.update(THEMES[theme_key]) 
        # Cập nhật màu nền các frame
        self.root.config(bg=THEME["bg_main"])
        self.stats_frame.config(bg=THEME["bg_main"])
        self.stats_container.config(bg=THEME["bg_main"])
        self.left_btn_frame.config(bg=THEME["bg_main"])
        self.right_btn_frame.config(bg=THEME["bg_main"])
        self.game_frame.config(bg=THEME["bg_main"])
        
        # Cập nhật màu nút
        for btn in [self.hint_btn, self.trophy_btn, self.settings_btn, self.reset_btn, self.theme_btn, self.donate_btn] if hasattr(self, 'donate_btn') else [self.hint_btn, self.trophy_btn, self.settings_btn, self.reset_btn, self.theme_btn]:
            btn.config(bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"])
            
        self.create_grid()
        self.update_gui()
        self.close_all_panels()

    def show_theme_panel(self):
        """Hiện bảng chọn giao diện."""
        self.close_all_panels()
        self.theme_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.theme_panel.place(relx=0.5, rely=0.5, anchor="center", width=280, height=360)
        tk.Label(self.theme_panel, text="CHỌN CHỦ ĐỀ 🎨", font=("Arial", 14, "bold"), bg=THEME["bg_revealed"], fg=THEME["fg_text"]).pack(pady=15)
        
        # Các nút chọn theme...
        tk.Button(self.theme_panel, text="🟡 Vàng Cổ Điển", font=("Arial", 11, "bold"), 
                  bg="#EBC17E", fg="#3E2723", width=20, bd=2, relief="raised", command=lambda: self.apply_theme("retro")).pack(pady=5)
        tk.Button(self.theme_panel, text="🔴 Hỏa Diệm Sơn", font=("Arial", 11, "bold"), 
                  bg="#EF9A9A", fg="#B71C1C", width=20, bd=2, relief="raised", command=lambda: self.apply_theme("red")).pack(pady=5)
        tk.Button(self.theme_panel, text="🔵 Mây Trời (Sáng)", font=("Arial", 11, "bold"), 
                  bg="#BBDEFB", fg="#0D47A1", width=20, bd=2, relief="raised", command=lambda: self.apply_theme("blue")).pack(pady=5)
        tk.Button(self.theme_panel, text="🌸 Sakura (Hồng)", font=("Arial", 11, "bold"), 
                  bg="#F8BBD0", fg="#880E4F", width=20, bd=2, relief="raised", command=lambda: self.apply_theme("pink")).pack(pady=5)
        
        tk.Button(self.theme_panel, text="✕ Đóng", bg=THEME["bg_revealed"], fg="red", bd=0, font=("Arial", 11), command=self.close_all_panels).pack(side="bottom", pady=10)

    def give_hint(self):
        """Bắt đầu quy trình gợi ý (kích hoạt panel xác nhận)."""
        if self.first_click or self.game_over: return
        self.show_hint_confirm_panel()

    def show_hint_confirm_panel(self):
        """Hỏi người chơi có chắc muốn dùng gợi ý không (bị phạt thời gian)."""
        self.close_all_panels()
        self.hint_confirm_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.hint_confirm_panel.place(relx=0.5, rely=0.5, anchor="center", width=300, height=200)
        tk.Label(self.hint_confirm_panel, text="DÙNG GỢI Ý?", font=("Arial", 14, "bold"), bg=THEME["bg_revealed"], fg=THEME["fg_text"]).pack(pady=15)
        tk.Label(self.hint_confirm_panel, text="Cộng thêm 50 GIÂY.\nBạn có chắc không?", font=("Arial", 11), bg=THEME["bg_revealed"], fg="#333").pack(pady=5)
        btn_frame = tk.Frame(self.hint_confirm_panel, bg=THEME["bg_revealed"])
        btn_frame.pack(pady=15)
        tk.Button(btn_frame, text="CÓ", bg="#FF6347", fg="white", width=8, bd=2, relief="raised", command=self.execute_hint).pack(side="left", padx=15)
        tk.Button(btn_frame, text="KHÔNG", bg="#98fb98", width=8, bd=2, relief="raised", command=self.close_all_panels).pack(side="left", padx=15)

    def execute_hint(self):
        """Thực hiện gợi ý: Tìm 1 ô an toàn chưa mở -> Mở nó -> Phạt 50s."""
        self.close_all_panels()
        found = False
        # Duyệt qua các ô, ưu tiên ô có giá trị thấp (0, 1...) để mở trước
        for target_value in range(9): 
            if found: break 
            for r in range(self.height):
                if found: break
                for c in range(self.width):
                    if self.visible_board[r][c] == 'hidden' and self.solution_board[r][c] == target_value:
                        self.seconds_elapsed += 50 # Phạt
                        self.timer_label.config(text=f"{min(self.seconds_elapsed, 999):03}")
                        logic.reveal(self.solution_board, self.visible_board, r, c)
                        self.update_gui() 
                        # Kiểm tra xem gợi ý có vô tình làm thắng game luôn không
                        if logic.check_win(self.solution_board, self.visible_board):
                            self.game_over = True
                            self.reset_btn.config(text="😎")
                            self.play_win_sound()
                            self.process_win()
                        found = True 
                        break 

    def change_difficulty(self, w, h, m, diff_name):
        """Thay đổi độ khó và reset game."""
        self.width = w
        self.height = h
        self.num_mines = m
        self.current_difficulty = diff_name
        self.close_all_panels()
        self.reset_game() 

    def show_settings_panel(self):
        """Hiện bảng cài đặt độ khó."""
        self.close_all_panels()
        self.settings_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.settings_panel.place(relx=0.5, rely=0.5, anchor="center", width=240, height=400)
        tk.Label(self.settings_panel, text="CHỌN ĐỘ KHÓ", font=("Arial", 12, "bold"), bg=THEME["bg_revealed"], fg=THEME["fg_text"]).pack(pady=10)
        
        # Hàm con tạo nút bấm độ khó cho gọn code
        def btn(txt, w, h, m, diff, col):
            tk.Button(self.settings_panel, text=txt, font=("Arial", 10, "bold"), bg=col, bd=2, relief="raised", command=lambda: self.change_difficulty(w, h, m, diff)).pack(fill="x", padx=25, pady=4)
        
        btn("Dễ (9x9)", 9, 9, 10, "easy", "#98fb98")
        btn("Vừa (16x16)", 16, 16, 40, "medium", "#87cefa")
        btn("Khó (30x16)", 30, 16, 99, "hard", "#ffb6c1")
        btn("Cực (30x24)", 30, 24, 160, "expert", "#D8BFD8")
        
        tk.Frame(self.settings_panel, height=2, bg=THEME["bg_main"]).pack(fill="x", pady=8)
        tk.Button(self.settings_panel, text="📖 Cách chơi", font=("Arial", 10, "bold"), bg="#FFFACD", bd=2, relief="raised", command=self.show_help_panel).pack(fill="x", padx=25, pady=4)
        tk.Button(self.settings_panel, text="Thoát Game", font=("Arial", 10, "bold"), bg="#A0522D", fg="white", bd=2, relief="raised", command=self.root.quit).pack(fill="x", padx=25, pady=5)
        tk.Button(self.settings_panel, text="✕", bg=THEME["bg_revealed"], fg="red", bd=0, font=("Arial", 12, "bold"), command=self.close_all_panels).place(relx=1.0, rely=0.0, anchor="ne", x=-2, y=2)

    def show_help_panel(self):
        """Hiện hướng dẫn chơi."""
        self.close_all_panels()
        self.help_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.help_panel.place(relx=0.5, rely=0.5, anchor="center", width=320, height=360)
        tk.Label(self.help_panel, text="CÁCH CHƠI", font=("Arial", 14, "bold"), bg=THEME["bg_revealed"], fg=THEME["fg_text"]).pack(pady=10)
        help_text = "1. Click TRÁI mở ô.\n2. Click PHẢI cắm cờ 🚩.\n3. Số trên ô là số mìn xung quanh.\n4. Trúng bom 💣 -> THUA.\n5. Hết ô an toàn -> THẮNG.\n6. Nút 💡: Gợi ý (+50 giây phạt)."
        tk.Label(self.help_panel, text=help_text, font=("Arial", 11), bg=THEME["bg_revealed"], fg="#333", justify="left", padx=10).pack(pady=5)
        tk.Button(self.help_panel, text="Đã hiểu", font=("Arial", 11, "bold"), bg="#98fb98", bd=2, relief="raised", command=self.close_all_panels).pack(pady=15, ipadx=20)

    def show_donate_panel(self):
        """Hiện mã QR donate."""
        self.close_all_panels()
        self.donate_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.donate_panel.place(relx=0.5, rely=0.5, anchor="center", width=350, height=400)
        tk.Label(self.donate_panel, text="ỦNG HỘ TÁC GIẢ ❤️", font=("Arial", 16, "bold"), bg=THEME["bg_revealed"], fg="#D32F2F").pack(pady=20)
        qr_frame = tk.Frame(self.donate_panel, bg="white", bd=5, relief="ridge")
        qr_frame.pack(pady=10, padx=20) 
        try:
            self.qr_image = tk.PhotoImage(file="qr.png")
            if self.qr_image.width() > 250: self.qr_image = self.qr_image.subsample(2, 2) 
            tk.Label(qr_frame, image=self.qr_image, bg="white").pack(padx=10, pady=10)
        except Exception:
            tk.Label(qr_frame, text="[QR CODE]\n\nChưa có file 'qr.png'", font=("Arial", 12), bg="white", fg="gray", width=20, height=8).pack()
        tk.Label(self.donate_panel, text="Cảm ơn bạn đã chơi game!", font=("Arial", 11, "italic"), bg=THEME["bg_revealed"]).pack(pady=15)
        tk.Button(self.donate_panel, text="Đóng", font=("Arial", 10, "bold"), bg="#98fb98", bd=2, relief="raised", width=10, command=self.close_all_panels).pack(pady=5)
        tk.Button(self.donate_panel, text="✕", bg=THEME["bg_revealed"], fg="red", bd=0, font=("Arial", 12, "bold"), command=self.close_all_panels).place(relx=1.0, rely=0.0, anchor="ne", x=-2, y=2)

    def show_game_over_panel(self, won):
        """Hiện bảng thông báo Thắng/Thua."""
        self.close_all_panels()
        self.game_over_panel = tk.Frame(self.root, bg=THEME["bg_revealed"], bd=4, relief="raised")
        self.game_over_panel.place(relx=0.5, rely=0.5, anchor="center", width=260, height=220)
        # Chọn tiêu đề và màu sắc dựa trên kết quả
        title, col, icon = ("CHIẾN THẮNG!", "#2E8B57", "😎") if won else ("GAME OVER", "#B22222", "😵")
        tk.Label(self.game_over_panel, text=title, font=("Arial", 16, "bold"), bg=THEME["bg_revealed"], fg=col).pack(pady=(20, 5))
        tk.Label(self.game_over_panel, text=icon, font=("Arial", 30), bg=THEME["bg_revealed"]).pack(pady=0)
        tk.Label(self.game_over_panel, text=f"Thời gian: {self.seconds_elapsed} giây", font=("Arial", 12, "bold"), bg=THEME["bg_revealed"], fg="#333").pack(pady=5)
        tk.Button(self.game_over_panel, text="Chơi lại", font=("Arial", 11, "bold"), bg=THEME["bg_tile"], bd=2, relief="raised", command=self.reset_game).pack(side="left", expand=True, padx=10, pady=10)
        tk.Button(self.game_over_panel, text="Thoát", font=("Arial", 11, "bold"), bg="#A0522D", fg="white", bd=2, relief="raised", command=self.root.quit).pack(side="right", expand=True, padx=10, pady=10)

    def process_win(self):
        """Xử lý sự kiện thắng game."""
        if self.check_new_record(): self.show_name_input_panel() # Nếu kỷ lục -> Nhập tên
        else: self.show_game_over_panel(won=True) # Nếu không -> Chỉ báo thắng

    # =========================================================================
    # PHẦN 7: CORE GAMEPLAY (LOGIC TRÒ CHƠI)
    # =========================================================================
    def create_grid(self):
        """Tạo lưới các nút (Button) tương ứng với bàn cờ."""
        # Xóa các nút cũ trước khi vẽ lại
        for row in self.buttons:
            for btn in row: btn.destroy()
        self.buttons = []
        
        # Điều chỉnh cỡ chữ theo kích thước bàn cờ
        if self.width > 20: font_size = 8; btn_width = 2
        elif self.width > 10: font_size = 10; btn_width = 2
        else: font_size = 14; btn_width = 2
        self.current_font_size = font_size
        
        # Vòng lặp tạo Button
        for r in range(self.height):
            row_buttons = []
            for c in range(self.width):
                btn = tk.Button(self.game_frame, text=' ', width=btn_width, height=1, font=("Arial", font_size, "bold"), bd=2, relief="raised", bg=THEME["bg_tile"], activebackground=THEME["bg_active"], fg=THEME["fg_text"])
                # Gán sự kiện chuột trái và phải
                btn.bind("<Button-1>", lambda event, r=r, c=c: self.on_left_click(r, c))
                btn.bind("<Button-3>", lambda event, r=r, c=c: self.on_right_click(r, c))
                btn.grid(row=r, column=c)
                row_buttons.append(btn)
            self.buttons.append(row_buttons)
        self.game_frame.pack(padx=10, pady=10)

    def reset_game(self):
        """Đưa game về trạng thái ban đầu để chơi mới."""
        self.close_all_panels()
        if self.timer_job: self.root.after_cancel(self.timer_job); self.timer_job = None
        
        # Reset biến
        self.first_click, self.game_over, self.flags_placed, self.seconds_elapsed = True, False, 0, 0
        self.solution_board, self.visible_board = None, None
        
        # Reset giao diện
        self.mine_counter_label.config(text=f"{self.num_mines:03}")
        self.timer_label.config(text="000")
        self.reset_btn.config(text="🙂")
        
        # Nếu kích thước bàn cờ thay đổi thì vẽ lại toàn bộ, không thì chỉ reset text
        rows, cols = len(self.buttons), len(self.buttons[0]) if self.buttons else 0
        if rows != self.height or cols != self.width: self.create_grid()
        else:
            for r in range(self.height):
                for c in range(self.width):
                    self.buttons[r][c].config(text=' ', bg=THEME["bg_tile"], state='normal', relief='raised', font=("Arial", self.current_font_size, "bold"), fg=THEME["fg_text"])

    def on_left_click(self, r, c):
        """Xử lý click chuột TRÁI (Mở ô)."""
        if self.game_over: return
        if self.visible_board and self.visible_board[r][c] == 'flagged': return # Không mở ô có cờ
        
        # --- LẦN CLICK ĐẦU TIÊN ---
        if self.first_click:
            # Tạo bảng logic, đảm bảo vị trí (r,c) không có mìn
            self.solution_board = logic.create_solution_board(self.width, self.height, self.num_mines, r, c)
            self.visible_board = logic.create_visible_board(self.width, self.height)
            self.first_click = False 
            self.update_mine_counter()
            self.update_timer()
            
        # --- NẾU TRÚNG MÌN ---
        if self.solution_board[r][c] == logic.MINE_VALUE:
            self.game_over = True
            self.play_explosion_sound() 
            self.reveal_all_mines()     
            self.shake_window()         
            self.reset_btn.config(text="😵")
            # Đợi 800ms rồi hiện bảng thua
            self.root.after(800, lambda: self.show_game_over_panel(won=False))
            return
            
        # --- NẾU AN TOÀN ---
        logic.reveal(self.solution_board, self.visible_board, r, c) # Gọi hàm loang từ file logic
        self.update_gui() # Cập nhật hình ảnh
        
        # Kiểm tra thắng
        if logic.check_win(self.solution_board, self.visible_board):
            self.game_over = True
            self.reset_btn.config(text="😎")
            self.play_win_sound()
            self.process_win() 

    def on_right_click(self, r, c):
        """Xử lý click chuột PHẢI (Cắm cờ)."""
        if self.game_over or self.first_click: return
        if self.visible_board[r][c] == 'revealed': return # Đã mở thì không cắm cờ được
        
        # Đổi trạng thái Hidden <-> Flagged
        if self.visible_board[r][c] == 'hidden':
            self.visible_board[r][c] = 'flagged'
            self.flags_placed += 1
        elif self.visible_board[r][c] == 'flagged':
            self.visible_board[r][c] = 'hidden'
            self.flags_placed -= 1
        
        self.update_gui()
        self.update_mine_counter()

    def update_mine_counter(self): 
        """Cập nhật số mìn còn lại trên Header."""
        self.mine_counter_label.config(text=f"{self.num_mines - self.flags_placed:03}")
        
    def update_timer(self):
        """Hàm đệ quy để đếm giờ (mỗi 1 giây gọi lại chính nó)."""
        if self.game_over: return
        self.timer_label.config(text=f"{min(self.seconds_elapsed, 999):03}")
        self.seconds_elapsed += 1
        self.timer_job = self.root.after(1000, self.update_timer)
        
    def update_gui(self):
        """Đồng bộ giao diện với trạng thái logic (quan trọng)."""
        for r in range(self.height):
            for c in range(self.width):
                btn = self.buttons[r][c]
                # Nếu ô đã được mở
                if self.visible_board[r][c] == 'revealed':
                    val = self.solution_board[r][c]
                    if val == logic.MINE_VALUE: # Là mìn
                        btn.config(text="💣", bg=THEME["bg_mine_hit"], disabledforeground=THEME["fg_mine"], state="disabled", relief="sunken")
                    elif val == 0: # Ô rỗng
                        btn.config(text=" ", bg=THEME["bg_revealed"], state="disabled", relief="sunken")
                    else: # Ô có số
                        btn.config(text=str(val), bg=THEME["bg_revealed"], state="disabled", relief="sunken", disabledforeground=NUMBER_COLORS[val])
                # Nếu ô đang cắm cờ
                elif self.visible_board[r][c] == 'flagged': 
                    btn.config(text="🚩", bg=THEME["bg_tile"], fg=THEME["fg_flag"], state="normal", relief="raised")
                # Nếu ô đang ẩn
                else: 
                    btn.config(text=" ", bg=THEME["bg_tile"], state="normal", relief="raised")

if __name__ == "__main__":
    root = tk.Tk() 
    game = MinesweeperGUI(root)
    root.mainloop()