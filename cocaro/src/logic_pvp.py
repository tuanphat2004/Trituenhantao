EMPTY = '.'
def is_win(board, player, board_size):
    directions = [(1, 0), (0, 1), (1, 1), (1, -1)]
    for x in range(board_size):
        for y in range(board_size):
            if board[x][y] != player:
                continue
            for dx, dy in directions:
                count = 1
                for step in range(1, 5 if board_size >= 5 else board_size):
                    nx, ny = x + dx * step, y + dy * step
                    if 0 <= nx < board_size and 0 <= ny < board_size and board[nx][ny] == player:
                        count += 1
                    else:
                        break
                if count >= (5 if board_size >= 5 else board_size):
                    return True
    return False