import random

# Giá trị đại diện cho quả mìn (dùng số âm để khác biệt với số gợi ý 0-8)
MINE_VALUE = -1

def create_solution_board(width, height, num_mines, first_row, first_col):
    """
    Tạo bảng đáp án (chứa mìn và số).
    Đảm bảo lượt click đầu tiên (first_row, first_col) luôn an toàn.
    """
    # 1. Khởi tạo bảng rỗng toàn số 0 (kích thước height x width)
    board = [[0 for _ in range(width)] for _ in range(height)]

    # 2. Rải mìn ngẫu nhiên
    mines_placed = 0
    while mines_placed < num_mines:
        # Chọn tọa độ ngẫu nhiên
        row = random.randint(0, height - 1)
        col = random.randint(0, width - 1)
        
        # Kiểm tra "Vùng an toàn": 
        # Là ô người chơi click đầu tiên và các ô bao quanh nó (khoảng cách <= 1)
        is_in_safe_zone = (abs(row - first_row) <= 1) and (abs(col - first_col) <= 1)
        
        # Chỉ đặt mìn nếu: Ô đó chưa có mìn VÀ Không nằm trong vùng an toàn
        if board[row][col] != MINE_VALUE and not is_in_safe_zone:
            board[row][col] = MINE_VALUE # Đặt mìn vào
            mines_placed += 1            # Tăng số lượng mìn đã đặt

    # 3. Tính số gợi ý cho các ô không phải mìn
    for r in range(height):     # Duyệt qua từng dòng
        for c in range(width):  # Duyệt qua từng cột
            
            # Nếu ô này là mìn rồi thì bỏ qua, không cần tính số
            if board[r][c] == MINE_VALUE:
                continue
            
            # Đếm số lượng mìn xung quanh ô (r, c)
            mine_count = 0
            # Duyệt 8 ô lân cận (trên, dưới, trái, phải, chéo)
            for dr in [-1, 0, 1]: 
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue # Bỏ qua chính nó
                    
                    # Tính tọa độ ô lân cận
                    nr, nc = r + dr, c + dc
                    
                    # Kiểm tra xem ô lân cận có nằm trong bảng không
                    if 0 <= nr < height and 0 <= nc < width:
                        # Nếu ô lân cận là mìn -> Tăng biến đếm
                        if board[nr][nc] == MINE_VALUE:
                            mine_count += 1
            
            # Ghi kết quả đếm được vào ô hiện tại
            board[r][c] = mine_count
            
    return board

def create_visible_board(width, height):
    """
    Tạo bảng hiển thị cho người chơi.
    Ban đầu tất cả đều ở trạng thái 'hidden' (bị che).
    """
    return [['hidden' for _ in range(width)] for _ in range(height)]

def reveal(solution_board, visible_board, row, col):
    """
    Hàm mở ô (sử dụng Đệ quy để loang ra các ô trống).
    """
    height = len(solution_board)
    width = len(solution_board[0])

    # 1. Điều kiện dừng: Nếu tọa độ nằm ngoài bảng -> Dừng lại
    if not (0 <= row < height and 0 <= col < width):
        return 
    
    # 2. Điều kiện dừng: Nếu ô này đã mở rồi -> Dừng lại (tránh lặp vô tận)
    if visible_board[row][col] == 'revealed':
        return 

    # 3. Xử lý mở ô
    # Chỉ mở nếu ô đang bị che (tránh mở nhầm ô đang cắm cờ nếu sau này có thêm chức năng cắm cờ)
    if visible_board[row][col] == 'hidden':
        visible_board[row][col] = 'revealed' # Cập nhật trạng thái hiển thị

        # 4. Thuật toán Loang (Flood Fill):
        # Nếu ô vừa mở là số 0 (xung quanh an toàn tuyệt đối)
        # -> Tự động mở tiếp 8 ô xung quanh nó
        if solution_board[row][col] == 0:
            for dr in [-1, 0, 1]:
                for dc in [-1, 0, 1]:
                    if dr == 0 and dc == 0:
                        continue
                    # Gọi đệ quy hàm reveal cho ô lân cận
                    reveal(solution_board, visible_board, row + dr, col + dc)

def check_win(solution_board, visible_board):
    """
    Kiểm tra chiến thắng.
    Thắng khi: Tất cả các ô KHÔNG PHẢI MÌN đều đã được mở.
    """
    height = len(solution_board)
    width = len(solution_board[0])
    
    for r in range(height):
        for c in range(width):
            # Nếu gặp một ô KHÔNG phải mìn...
            if solution_board[r][c] != MINE_VALUE:
                # ...mà trạng thái vẫn là 'hidden' (chưa mở)
                if visible_board[r][c] == 'hidden':
                    return False # -> Chưa thắng, vẫn còn ô an toàn chưa mở
                
    return True # Đã duyệt hết bảng mà không vi phạm -> Thắng