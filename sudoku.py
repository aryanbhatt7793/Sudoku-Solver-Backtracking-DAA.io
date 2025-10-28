import pygame, sys, time

pygame.init()

# Constants
WIDTH, HEIGHT = 540, 600
ROWS, COLS = 9, 9
CELL = WIDTH // COLS
WHITE = (255,255,255)
BLACK = (0,0,0)
BLUE = (0,0,255)
RED = (255,0,0)
GREEN = (0,200,0)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sudoku Solver with Timer & Validation")

font = pygame.font.Font(None, 40)
small_font = pygame.font.Font(None, 30)

# Example Sudoku board (0 = empty)
board = [
    [5,3,0,0,7,0,0,0,0],
    [6,0,0,1,9,5,0,0,0],
    [0,9,8,0,0,0,0,6,0],
    [8,0,0,0,6,0,0,0,3],
    [4,0,0,8,0,3,0,0,1],
    [7,0,0,0,2,0,0,0,6],
    [0,6,0,0,0,0,2,8,0],
    [0,0,0,4,1,9,0,0,5],
    [0,0,0,0,8,0,0,7,9]
]

# Keep original numbers immutable
original_board = [row[:] for row in board]

selected = (0,0)
start_time = time.time()
TOTAL_TIME = 2*60  # 2 minutes

# Draw grid
def draw_grid():
    for i in range(ROWS+1):
        width = 3 if i % 3 == 0 else 1
        pygame.draw.line(screen, BLACK, (0,i*CELL), (WIDTH,i*CELL), width)
        pygame.draw.line(screen, BLACK, (i*CELL,0), (i*CELL,WIDTH), width)

# Draw numbers
def draw_numbers():
    for r in range(ROWS):
        for c in range(COLS):
            if board[r][c] != 0:
                color = BLACK if original_board[r][c] != 0 else BLUE
                text = font.render(str(board[r][c]), True, color)
                screen.blit(text, (c*CELL + CELL//3, r*CELL + CELL//5))

# Draw timer
def draw_timer():
    elapsed = int(time.time() - start_time)
    remaining = max(TOTAL_TIME - elapsed, 0)
    mins = remaining // 60
    secs = remaining % 60
    timer_text = small_font.render(f"Time Left: {mins:02d}:{secs:02d}", True, RED)
    screen.blit(timer_text, (10, WIDTH + 10))
    return remaining > 0

# Check valid placement
def is_valid(board, row, col, num):
    for i in range(9):
        if board[row][i] == num or board[i][col] == num:
            return False
    start_row, start_col = 3*(row//3), 3*(col//3)
    for i in range(3):
        for j in range(3):
            if board[start_row+i][start_col+j] == num:
                return False
    return True

# Backtracking solver with animation
def solve_visual(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1,10):
                    if is_valid(board,row,col,num):
                        board[row][col] = num
                        draw_board()
                        pygame.display.update()
                        pygame.time.delay(50)
                        if solve_visual(board):
                            return True
                        board[row][col] = 0
                        draw_board()
                        pygame.display.update()
                        pygame.time.delay(50)
                return False
    return True

# Fast backtracking solver (fills instantly)
def solve_fast(board):
    for row in range(9):
        for col in range(9):
            if board[row][col] == 0:
                for num in range(1, 10):
                    if is_valid(board,row,col,num):
                        board[row][col] = num
                        if solve_fast(board):
                            return True
                        board[row][col] = 0
                return False
    return True

# Check if board is full
def is_full(board):
    for row in board:
        if 0 in row:
            return False
    return True

# Check if board is correct
def is_correct(board):
    for r in range(9):
        for c in range(9):
            num = board[r][c]
            if num == 0 or not is_valid_place(board, r, c, num):
                return False
    return True

# Helper: validity ignoring current cell
def is_valid_place(board, row, col, num):
    for i in range(9):
        if i != col and board[row][i] == num:
            return False
    for i in range(9):
        if i != row and board[i][col] == num:
            return False
    start_row, start_col = 3*(row//3), 3*(col//3)
    for i in range(3):
        for j in range(3):
            r, c = start_row+i, start_col+j
            if (r != row or c != col) and board[r][c] == num:
                return False
    return True

# Draw everything
def draw_board():
    screen.fill(WHITE)
    draw_grid()
    draw_numbers()
    r,c = selected
    pygame.draw.rect(screen, BLUE, (c*CELL,r*CELL,CELL,CELL),3)
    draw_timer()

# Main loop
running = True
while running:
    draw_board()
    pygame.display.flip()

    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            running = False

        if e.type == pygame.MOUSEBUTTONDOWN:
            pos = pygame.mouse.get_pos()
            selected = (pos[1]//CELL, pos[0]//CELL)

        if e.type == pygame.KEYDOWN:
            r,c = selected
            # Arrow key movement
            if e.key == pygame.K_UP: r = max(r-1,0)
            if e.key == pygame.K_DOWN: r = min(r+1,8)
            if e.key == pygame.K_LEFT: c = max(c-1,0)
            if e.key == pygame.K_RIGHT: c = min(c+1,8)
            selected = (r,c)

            # Only editable cells
            if original_board[r][c] == 0:
                if e.key == pygame.K_1: board[r][c] = 1
                if e.key == pygame.K_2: board[r][c] = 2
                if e.key == pygame.K_3: board[r][c] = 3
                if e.key == pygame.K_4: board[r][c] = 4
                if e.key == pygame.K_5: board[r][c] = 5
                if e.key == pygame.K_6: board[r][c] = 6
                if e.key == pygame.K_7: board[r][c] = 7
                if e.key == pygame.K_8: board[r][c] = 8
                if e.key == pygame.K_9: board[r][c] = 9
                if e.key == pygame.K_DELETE or e.key == pygame.K_BACKSPACE:
                    board[r][c] = 0

            # Backtracking solver with animation
            if e.key == pygame.K_SPACE:
                solve_visual(board)

    # Check if board is full and wrong
    if is_full(board) and not is_correct(board):
        # Show OOPS message
        screen.fill(WHITE)
        msg = font.render("OOPS ANSWER IS WRONG!", True, RED)
        screen.blit(msg, (WIDTH//2 - 180, HEIGHT//2 - 20))
        pygame.display.flip()
        pygame.time.delay(2000)  # wait 2 seconds

        # Fill correct solution instantly
        solve_fast(board)

    # End game if timer finishes
    if not draw_timer():
        screen.fill(WHITE)
        end_text = font.render("Time's Up!", True, RED)
        screen.blit(end_text, (WIDTH//2 - 80, HEIGHT//2 - 20))
        pygame.display.flip()
        pygame.time.delay(3000)
        running = False

pygame.quit()
sys.exit()
