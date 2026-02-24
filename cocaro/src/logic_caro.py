
import sys
import random

EMPTY = '.'
HUMAN = 'X'
AI = 'O'


MAX_BOARD_SIZE = 15
zobrist_table = [[[random.randint(1, 2 ** 64 - 1) for _ in range(3)] for _ in range(MAX_BOARD_SIZE)] for _ in
                 range(MAX_BOARD_SIZE)]
player_map = {EMPTY: 0, HUMAN: 1, AI: 2}
transposition_table = {}


def compute_hash(board, board_size):
    h = 0
    for r in range(board_size):
        for c in range(board_size):
            piece = board[r][c]
            if piece != EMPTY:
                h ^= zobrist_table[r][c][player_map[piece]]
    return h



def get_win_condition(board_size):
    return 5 if board_size >= 5 else board_size


def check_win_at(board, player, last_move_r, last_move_c, board_size):
    win_length = get_win_condition(board_size)
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
        count = 1
        for i in range(1, win_length):
            r, c = last_move_r + i * dr, last_move_c + i * dc
            if not (0 <= r < board_size and 0 <= c < board_size and board[r][c] == player): break
            count += 1
        for i in range(1, win_length):
            r, c = last_move_r - i * dr, last_move_c - i * dc
            if not (0 <= r < board_size and 0 <= c < board_size and board[r][c] == player): break
            count += 1
        if count >= win_length: return True
    return False


def get_winning_line(board, player, last_move_r, last_move_c, board_size):
    win_length = get_win_condition(board_size)
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    for dr, dc in directions:
        line = [(last_move_r, last_move_c)]
        for i in range(1, win_length):
            r, c = last_move_r + i * dr, last_move_c + i * dc
            if not (0 <= r < board_size and 0 <= c < board_size and board[r][c] == player): break
            line.append((r, c))
        for i in range(1, win_length):
            r, c = last_move_r - i * dr, last_move_c - i * dc
            if not (0 <= r < board_size and 0 <= c < board_size and board[r][c] == player): break
            line.append((r, c))
        if len(line) >= win_length: return line
    return []


def find_threats(board, player, board_size, threat_len):
    threat_moves = set()
    for r in range(board_size):
        for c in range(board_size):
            if board[r][c] == EMPTY:
                board[r][c] = player
                win_length = threat_len
                directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
                for dr, dc in directions:
                    count = 1
                    for i in range(1, win_length):
                        nr, nc = r + i * dr, c + i * dc
                        if not (0 <= nr < board_size and 0 <= nc < board_size and board[nr][nc] == player): break
                        count += 1
                    for i in range(1, win_length):
                        nr, nc = r - i * dr, c - i * dc
                        if not (0 <= nr < board_size and 0 <= nc < board_size and board[nr][nc] == player): break
                        count += 1
                    if count >= win_length:
                        threat_moves.add((r, c));
                        break
                board[r][c] = EMPTY
    return list(threat_moves)


def get_valid_moves(board, board_size):

    if all(cell == EMPTY for row in board for cell in row):
        return [(board_size // 2, board_size // 2)]


    critical_moves = set()


    critical_moves.update(find_threats(board, AI, board_size, 5))
    critical_moves.update(find_threats(board, HUMAN, board_size, 5))


    critical_moves.update(find_threats(board, AI, board_size, 4))
    critical_moves.update(find_threats(board, HUMAN, board_size, 4))


    if critical_moves:

        return list(critical_moves)


    potential_moves = set()
    for r in range(board_size):
        for c in range(board_size):
            if board[r][c] != EMPTY:
                # Chỉ tìm trong phạm vi 1 ô để giảm nhiễu
                for i in range(max(0, r - 1), min(board_size, r + 2)):
                    for j in range(max(0, c - 1), min(board_size, c + 2)):
                        if board[i][j] == EMPTY:
                            potential_moves.add((i, j))

    return list(potential_moves) if potential_moves else [(r, c) for r in range(board_size) for c in range(board_size)
                                                          if board[r][c] == EMPTY]


GRANDMASTER_SCORES = {
    "FIVE": 100000000,
    "LIVE_FOUR": 10000000,
    "DEAD_FOUR": 500000,
    "LIVE_THREE": 200000,
    "DEAD_THREE": 5000,
    "LIVE_TWO": 100,
    "DEAD_TWO": 10,
    "BROKEN_THREE": 4000
}


def evaluate(board, board_size):
    
    return evaluate_player(board, AI, board_size) - evaluate_player(board, HUMAN, board_size) * 1.5


def evaluate_player(board, player, board_size):
    total_score = 0
    opponent = HUMAN if player == AI else AI
    win_cond = get_win_condition(board_size)
    for r in range(board_size):
        for c in range(board_size):
            if c <= board_size - win_cond:
                window = [board[r][c + i] for i in range(win_cond)]
                before = board[r][c - 1] if c > 0 else opponent
                after = board[r][c + win_cond] if c + win_cond < board_size else opponent
                total_score += score_window(window, player, before, after)
            if r <= board_size - win_cond:
                window = [board[r + i][c] for i in range(win_cond)]
                before = board[r - 1][c] if r > 0 else opponent
                after = board[r + win_cond][c] if r + win_cond < board_size else opponent
                total_score += score_window(window, player, before, after)
            if r <= board_size - win_cond and c <= board_size - win_cond:
                window = [board[r + i][c + i] for i in range(win_cond)]
                before = board[r - 1][c - 1] if r > 0 and c > 0 else opponent
                after = board[r + win_cond][
                    c + win_cond] if r + win_cond < board_size and c + win_cond < board_size else opponent
                total_score += score_window(window, player, before, after)
            if r >= win_cond - 1 and c <= board_size - win_cond:
                window = [board[r - i][c + i] for i in range(win_cond)]
                before = board[r + 1][c - 1] if r < board_size - 1 and c > 0 else opponent
                after = board[r - win_cond][c + win_cond] if r >= win_cond and c + win_cond < board_size else opponent
                total_score += score_window(window, player, before, after)
    return total_score


def score_window(window, player, before, after):
    player_count = window.count(player)
    if window.count(HUMAN if player == AI else AI) > 0:
        return 0  # Bị chặn, không tính

    # Score cơ bản
    score = 0

    if player_count == 5:
        score = GRANDMASTER_SCORES["FIVE"]
    elif player_count == 4:
        if before == EMPTY and after == EMPTY:
            score = GRANDMASTER_SCORES["LIVE_FOUR"] + 5_000_000  # Bonus mạnh để ép nối
        elif before == EMPTY or after == EMPTY:
            score = GRANDMASTER_SCORES["DEAD_FOUR"] + 2_000_000
    elif player_count == 3:
        if before == EMPTY and after == EMPTY:
            score = GRANDMASTER_SCORES["LIVE_THREE"]
        elif before == EMPTY or after == EMPTY:
            score = GRANDMASTER_SCORES["DEAD_THREE"]
    elif player_count == 2:
        if before == EMPTY and after == EMPTY:
            score = GRANDMASTER_SCORES["LIVE_TWO"]
        elif before == EMPTY or after == EMPTY:
            score = GRANDMASTER_SCORES["DEAD_TWO"]

    # ✨ Ưu tiên nối dài
    if player_count >= 3 and (before == EMPTY or after == EMPTY):
        score += player_count * 1000  # Bonus nhỏ thêm

    return score



def move_ordering_score(board, board_size, move, player_to_move):
    r, c = move
    opponent = HUMAN if player_to_move == AI else AI

    # Điểm tấn công
    board[r][c] = player_to_move
    attack_score = evaluate_at_move(board, player_to_move, move, board_size)
    board[r][c] = EMPTY

    # Điểm chặn
    board[r][c] = opponent
    block_score = evaluate_at_move(board, opponent, move, board_size)
    board[r][c] = EMPTY

    # ✨ Bonus nối dài trực tiếp
    connect_bonus = 0
    for dr, dc in [(1,0), (0,1), (1,1), (1,-1)]:
        cnt = 1
        for i in range(1, 5):
            nr, nc = r + i * dr, c + i * dc
            if 0 <= nr < board_size and 0 <= nc < board_size and board[nr][nc] == player_to_move:
                cnt += 1
            else:
                break
        for i in range(1, 5):
            nr, nc = r - i * dr, c - i * dc
            if 0 <= nr < board_size and 0 <= nc < board_size and board[nr][nc] == player_to_move:
                cnt += 1
            else:
                break
        if cnt >= 3:
            connect_bonus += cnt * 5000  # Bonus mạnh hơn

    return attack_score + block_score * 1.1 + connect_bonus

def evaluate_at_move(board, player, move, board_size):

    r_move, c_move = move
    score = 0
    win_cond = get_win_condition(board_size)
    # Điểm số tạm thời chỉ dùng để sắp xếp
    SCORES = {"FOUR": 10000, "THREE": 100, "TWO": 1}
    for dr, dc in [(1, 0), (0, 1), (1, 1), (1, -1)]:
        # Kiểm tra 4 hướng xung quanh nước đi
        for i in range(1 - win_cond, 1):
            window = []
            valid = True
            for j in range(win_cond):
                r, c = r_move + (i + j) * dr, c_move + (i + j) * dc
                if not (0 <= r < board_size and 0 <= c < board_size):
                    valid = False;
                    break
                window.append(board[r][c])
            if valid:
                player_count = window.count(player)
                empty_count = window.count(EMPTY)
                if player_count + empty_count == win_cond:
                    if player_count == 4:
                        score += SCORES["FOUR"]
                    elif player_count == 3:
                        score += SCORES["THREE"]
                    elif player_count == 2:
                        score += SCORES["TWO"]
    return score



def minimax(board, board_size, depth, alpha, beta, maximizing):
    board_hash = compute_hash(board, board_size)
    if board_hash in transposition_table:
        stored_depth, stored_score, stored_move = transposition_table.get(board_hash, (0, 0, None))
        if stored_depth >= depth: return stored_move, stored_score

    valid_moves = get_valid_moves(board, board_size)
    if not valid_moves or depth == 0: return None, evaluate(board, board_size)


    player_to_move = AI if maximizing else HUMAN
    valid_moves.sort(key=lambda m: move_ordering_score(board, board_size, m, player_to_move), reverse=True)

    best_move = valid_moves[0]
    if maximizing:
        max_eval = -float('inf')
        for move in valid_moves:
            r, c = move
            board[r][c] = AI
            if check_win_at(board, AI, r, c, board_size):
                board[r][c] = EMPTY;
                transposition_table[board_hash] = (depth, GRANDMASTER_SCORES["FIVE"], move);
                return move, GRANDMASTER_SCORES["FIVE"]
            _, eval_score = minimax(board, board_size, depth - 1, alpha, beta, False)
            board[r][c] = EMPTY
            if eval_score > max_eval: max_eval = eval_score; best_move = move
            alpha = max(alpha, eval_score)
            if beta <= alpha: break
        transposition_table[board_hash] = (depth, max_eval, best_move);
        return best_move, max_eval
    else:
        min_eval = float('inf')
        for move in valid_moves:
            r, c = move
            board[r][c] = HUMAN
            if check_win_at(board, HUMAN, r, c, board_size):
                board[r][c] = EMPTY;
                transposition_table[board_hash] = (depth, -GRANDMASTER_SCORES["FIVE"], move);
                return move, -GRANDMASTER_SCORES["FIVE"]
            _, eval_score = minimax(board, board_size, depth - 1, alpha, beta, True)
            board[r][c] = EMPTY
            if eval_score < min_eval: min_eval = eval_score; best_move = move
            beta = min(beta, eval_score)
            if beta <= alpha: break
        transposition_table[board_hash] = (depth, min_eval, best_move);
        return best_move, min_eval