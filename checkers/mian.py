import pygame
from checkers.checkers.Rule1 import WHITE, BLACK
from checkers.checkers.Rule2 import Board
from checkers.algoritm import minimax, DIFFICULTY_DEPTHS
from UI.theme import THEME, WIDTH, HEIGHT, load_fonts
from UI.board_ui import BoardUI
from UI.screens import ScreenUI

window = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Checkers")
FPS = 30

def piece_code(piece):
    code = "B" if piece.color == BLACK else "W"
    if piece.king:
        code += "K"
    return code

def to_ui_grid(board):
    grid = []
    for row in board.grid:
        Row = []
        for piece in row:
            if piece is None:
                Row.append(None)
            else:
                Row.append(piece_code(piece))
        grid.append(Row)
    return grid

def result_text(game_state):
    if game_state == "draw":
        return "It's a Draw!"
    if game_state == WHITE:
        return "You Win!"
    return "Computer Wins!"

def new_game():
    return Board(), WHITE, 0

def play_move(board, move, no_progress, board_ui, clock):
    row, col = move.start
    piece = board.get(row, col)

    board_ui.animate_move(window, to_ui_grid(board), move.path, piece_code(piece), THEME, clock )

    # draw counter: reset on a capture or when a normal piece moves
    if move.is_capture() or not piece.king:
        no_progress = 0
    else:
        no_progress += 1

    return board.apply(move), no_progress

def main():
    clock = pygame.time.Clock()
    fonts = load_fonts()
    board_ui = BoardUI()
    screens = ScreenUI(fonts)

    state = "MENU"
    difficulty = ""
    board, turn, no_progress = new_game()
    selected = None
    moves = []
    winner = None

    run = True
    while run:
        clock.tick(FPS)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False

            if state != "PLAYING":
                action = screens.handle_click(event, state)

                if action == "PLAY":
                    state = "DIFFICULTY"
                elif action in ("Easy", "Medium", "Hard"):
                    difficulty = action
                    board, turn, no_progress = new_game()
                    selected, moves, winner = None, [], None
                    state = "PLAYING"
                elif action == "RESET":
                    board, turn, no_progress = new_game()
                    selected, moves, winner = None, [], None
                    state = "PLAYING"
                elif action == "MENU":
                    state = "MENU"
                elif action == "QUIT":
                    run = False
                continue

            if turn == WHITE and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                cell = board_ui.pixel_to_cell(event.pos)
                if cell is None:
                    continue

                chosen = None
                for m in moves:
                    if m.end == cell:
                        chosen = m
                        break

                if selected is not None and chosen:
                    board, no_progress = play_move(board, chosen, no_progress, board_ui, clock)
                    selected, moves = None, []
                    turn = BLACK
                    winner = board.winner(turn, no_progress)
                    if winner is not None:
                        state = "GAME_OVER"
                else:
                    piece = board.get(*cell)
                    if piece is not None and piece.color == WHITE:
                        selected = cell
                        moves = board.get_moves_from(WHITE, *cell)
                    else:
                        selected, moves = None, []

        if state == "MENU":
            screens.draw_menu(window, THEME)
        elif state == "DIFFICULTY":
            screens.draw_difficulty(window, THEME, difficulty)
        else:
            valid = {}
            for m in moves:
                valid[m.end] = m.is_capture()

            hover = None
            if state == "PLAYING" and turn == WHITE:
                hover = board_ui.pixel_to_cell(pygame.mouse.get_pos())

            board_ui.draw(window, to_ui_grid(board), THEME, selected=selected, valid_moves=valid, hover_cell=hover)

            if state == "GAME_OVER":
                screens.draw_game_over(window, THEME, result_text(winner))

        pygame.display.flip()

        if state == "PLAYING" and turn == BLACK:
            pygame.time.wait(250)
            _, move = minimax(board, DIFFICULTY_DEPTHS[difficulty], BLACK)

            if move is not None:
                board, no_progress = play_move(board, move, no_progress, board_ui, clock)
            turn = WHITE
            winner = board.winner(turn, no_progress)
            if winner is not None:
                state = "GAME_OVER"

    pygame.quit()

if __name__ == "__main__":
    main()
