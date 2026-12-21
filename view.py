import pygame

pygame.init()

WIDTH = 640
HEIGHT = 700
CAPTION = "Othello AI by Barack, Rehan, Sha, Aiden"

BACKGROUND = (25, 25, 25)
GREEN_1 = (0, 138, 0)
GREEN_2 = (0, 130, 0)
LINE_COLOR = (0, 64, 0)
MOVE_COLOR = (0, 100, 0)
BLACK = (20, 20, 20)
WHITE = (245, 245, 245)
TEXT_COLOR = (255, 255, 255)

BOARD_SIZE = min(WIDTH, HEIGHT - 80)
CELL_SIZE = BOARD_SIZE // 8
BOARD_PIXELS = CELL_SIZE * 8
PIECE_SIZE = int(CELL_SIZE * 0.42)


class Othello:
    def __init__(self, model):
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))
        pygame.display.set_caption(CAPTION)
        self.font = pygame.font.SysFont(None, 26)
        self.model = model

    def pixel_to_grid(self, x, y):
        if x >= BOARD_PIXELS or y >= BOARD_PIXELS:
            return None

        row = y // CELL_SIZE
        col = x // CELL_SIZE

        if row >= 8 or col >= 8:
            return None

        return row, col

    def handle_event(self, event, human_turn):
        if event.type == pygame.QUIT:
            return "quit", None

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r:
                return "reset", None

        if event.type == pygame.MOUSEBUTTONDOWN and human_turn:
            move = self.pixel_to_grid(event.pos[0], event.pos[1])

            if move is not None:
                valid_moves = self.model.get_valid_moves(
                    self.model.current_player
                )

                if move in valid_moves:
                    return "move", move

        return None, None

    def draw_board(self, status=""):
        self.screen.fill(BACKGROUND)

        for row in range(8):
            for col in range(8):
                x = col * CELL_SIZE
                y = row * CELL_SIZE

                if (row + col) % 2 == 0:
                    color = GREEN_1
                else:
                    color = GREEN_2

                pygame.draw.rect(
                    self.screen, color,
                    (x, y, CELL_SIZE, CELL_SIZE)
                )

        for i in range(9):
            position = i * CELL_SIZE

            pygame.draw.line(
                self.screen, LINE_COLOR,
                (position, 0), (position, BOARD_PIXELS), 1
            )

            pygame.draw.line(
                self.screen, LINE_COLOR,
                (0, position), (BOARD_PIXELS, position), 1
            )

        if not self.model.is_terminal():
            moves = self.model.get_valid_moves(
                self.model.current_player
            )

            for row, col in moves:
                center = (
                    col * CELL_SIZE + CELL_SIZE // 2,
                    row * CELL_SIZE + CELL_SIZE // 2
                )

                pygame.draw.circle(
                    self.screen, MOVE_COLOR, center, 6
                )

        for row in range(8):
            for col in range(8):
                piece = self.model.grid[row][col]

                if piece != ' ':
                    center = (
                        col * CELL_SIZE + CELL_SIZE // 2,
                        row * CELL_SIZE + CELL_SIZE // 2
                    )

                    if piece == 'B':
                        color = BLACK
                    else:
                        color = WHITE

                    pygame.draw.circle(
                        self.screen, color, center, PIECE_SIZE
                    )

        black_score, white_score = self.model.get_score()

        if self.model.current_player == 'B':
            turn = "Black's turn"
        else:
            turn = "White's turn"

        score_text = self.font.render(
            f"Black: {black_score} | White: {white_score} | {turn}",
            True, TEXT_COLOR
        )

        self.screen.blit(score_text, (10, BOARD_PIXELS + 8))

        if status:
            status_text = self.font.render(
                status, True, TEXT_COLOR
            )
            self.screen.blit(status_text, (10, BOARD_PIXELS + 34))
