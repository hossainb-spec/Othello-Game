import pygame
import random
import asyncio
from math import inf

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

# Part 1: Aiden

class HumanPlayer:
    def get_move(self, model):
        return None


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


# Part 2: Sha

class OthelloModel:
    N = 8
    EMPTY = ' '

    DIRECTIONS = [
        (-1, -1), (-1, 0), (-1, 1),
        (0, -1), (0, 1),
        (1, -1), (1, 0), (1, 1)
    ]

    def __init__(self):
        self.grid = [[self.EMPTY for _ in range(8)] for _ in range(8)]
        self.grid[3][3] = 'W'
        self.grid[4][4] = 'W'
        self.grid[3][4] = 'B'
        self.grid[4][3] = 'B'
        self.current_player = 'B'

    def _in_bounds(self, row, col):
        return 0 <= row < 8 and 0 <= col < 8

    def _get_flips_in_direction(self, row, col, dr, dc, player):
        flips = []
        r = row + dr
        c = col + dc
        opponent = 'W' if player == 'B' else 'B'

        while self._in_bounds(r, c):
            cell = self.grid[r][c]

            if cell == opponent:
                flips.append((r, c))
            elif cell == player:
                return flips
            else:
                return []

            r += dr
            c += dc

        return []

    def get_flips(self, row, col, player):
        if not self._in_bounds(row, col):
            return []

        if self.grid[row][col] != self.EMPTY:
            return []

        flips = []

        for dr, dc in self.DIRECTIONS:
            flips.extend(
                self._get_flips_in_direction(
                    row, col, dr, dc, player
                )
            )

        return flips

    def get_valid_moves(self, player):
        moves = []

        for row in range(8):
            for col in range(8):
                if self.get_flips(row, col, player):
                    moves.append((row, col))

        return moves

    def make_move(self, row, col, player=None):
        if player is None:
            player = self.current_player

        if player != self.current_player:
            return False

        flips = self.get_flips(row, col, player)

        if not flips:
            return False

        self.grid[row][col] = player

        for r, c in flips:
            self.grid[r][c] = player

        opponent = 'W' if player == 'B' else 'B'
        self.current_player = opponent

        if not self.get_valid_moves(opponent):
            if self.get_valid_moves(player):
                self.current_player = player

        return True

    def pass_turn(self):
        if self.get_valid_moves(self.current_player):
            return False

        if self.current_player == 'B':
            self.current_player = 'W'
        else:
            self.current_player = 'B'

        return True

    def is_terminal(self):
        return (
            not self.get_valid_moves('B')
            and not self.get_valid_moves('W')
        )

    def get_score(self):
        black = 0
        white = 0

        for row in self.grid:
            black += row.count('B')
            white += row.count('W')

        return black, white

    def check_winner(self):
        if not self.is_terminal():
            return None

        black, white = self.get_score()

        if black > white:
            return 'B'
        elif white > black:
            return 'W'

        return 'Draw'

    def clone(self):
        new_model = OthelloModel()
        new_model.grid = [row[:] for row in self.grid]
        new_model.current_player = self.current_player
        return new_model


# Part 3: Barack

class MinimaxAgent:
    WEIGHT_MATRIX = [
        [100, -20, 10, 5, 5, 10, -20, 100],
        [-20, -50, -2, -2, -2, -2, -50, -20],
        [10, -2, 1, 1, 1, 1, -2, 10],
        [5, -2, 1, 0, 0, 1, -2, 5],
        [5, -2, 1, 0, 0, 1, -2, 5],
        [10, -2, 1, 1, 1, 1, -2, 10],
        [-20, -50, -2, -2, -2, -2, -50, -20],
        [100, -20, 10, 5, 5, 10, -20, 100]
    ]

    def __init__(self, player='W', depth=3):
        self.player = player
        self.opponent = 'W' if player == 'B' else 'B'
        self.depth = depth
        self.nodes_visited = 0

    def get_move(self, model):
        self.nodes_visited = 0

        if model.current_player != self.player:
            return None

        moves = model.get_valid_moves(self.player)

        if not moves:
            return None

        best_score = -inf
        best_move = None
        alpha = -inf
        beta = inf

        for move in moves:
            new_model = model.clone()
            new_model.make_move(move[0], move[1], self.player)

            score, unused_move = self.minimax(
                new_model, self.depth - 1, alpha, beta
            )

            if score > best_score:
                best_score = score
                best_move = move

            alpha = max(alpha, best_score)

        return best_move

    def evaluate(self, model):
        if model.is_terminal():
            black, white = model.get_score()

            if self.player == 'B':
                difference = black - white
            else:
                difference = white - black

            if difference > 0:
                return 10000
            elif difference < 0:
                return -10000

            return 0

        score = 0

        for row in range(8):
            for col in range(8):
                if model.grid[row][col] == self.player:
                    score += self.WEIGHT_MATRIX[row][col]
                elif model.grid[row][col] == self.opponent:
                    score -= self.WEIGHT_MATRIX[row][col]

        my_moves = len(model.get_valid_moves(self.player))
        opponent_moves = len(model.get_valid_moves(self.opponent))

        score += 5 * (my_moves - opponent_moves)

        return score

    def minimax(self, model, depth, alpha, beta):
        self.nodes_visited += 1

        if depth == 0 or model.is_terminal():
            return self.evaluate(model), None

        player = model.current_player
        moves = model.get_valid_moves(player)

        if not moves:
            new_model = model.clone()
            new_model.pass_turn()

            return self.minimax(
                new_model, depth - 1, alpha, beta
            )

        if player == self.player:
            best_score = -inf
            best_move = None

            for move in moves:
                new_model = model.clone()
                new_model.make_move(move[0], move[1], player)

                score, unused_move = self.minimax(
                    new_model, depth - 1, alpha, beta
                )

                if score > best_score:
                    best_score = score
                    best_move = move

                alpha = max(alpha, best_score)

                if beta <= alpha:
                    break

            return best_score, best_move

        else:
            best_score = inf
            best_move = None

            for move in moves:
                new_model = model.clone()
                new_model.make_move(move[0], move[1], player)

                score, unused_move = self.minimax(
                    new_model, depth - 1, alpha, beta
                )

                if score < best_score:
                    best_score = score
                    best_move = move

                beta = min(beta, best_score)

                if beta <= alpha:
                    break

            return best_score, best_move


# Part 4: Rehan

class RandomAgent:
    def __init__(self, player):
        self.player = player

    def get_move(self, model):
        moves = model.get_valid_moves(self.player)

        if moves:
            return random.choice(moves)

        return None


class OthelloGame:
    def __init__(self, player_b, player_w):
        self.model = OthelloModel()
        self.view = Othello(self.model)
        self.clock = pygame.time.Clock()
        self.players = {
            'B': player_b,
            'W': player_w
        }
        self.status = ""

    def reset(self):
        self.model = OthelloModel()
        self.view.model = self.model
        self.status = ""

    def make_move(self, move):
        player = self.model.current_player
        opponent = 'W' if player == 'B' else 'B'

        if self.model.make_move(move[0], move[1], player):
            if (
                not self.model.is_terminal()
                and self.model.current_player == player
            ):
                self.status = f"{opponent} has no moves! Turn skipped."
            else:
                self.status = ""

    async def run(self):
        while True:
            for event in pygame.event.get():
                player = self.players[self.model.current_player]
                human_turn = isinstance(player, HumanPlayer)

                action, move = self.view.handle_event(
                    event, human_turn
                )

                if action == "quit":
                    pygame.quit()
                    return

                if action == "reset":
                    self.reset()

                if action == "move":
                    self.make_move(move)

            if not self.model.is_terminal():
                moves = self.model.get_valid_moves(
                    self.model.current_player
                )

                if not moves:
                    passed_player = self.model.current_player
                    self.model.pass_turn()

                    self.status = f"{passed_player} has no moves! Turn skipped."

                    self.view.draw_board(self.status)
                    pygame.display.flip()
                    self.clock.tick(60)
                    await asyncio.sleep(0)
                    continue

                player = self.players[self.model.current_player]

                if not isinstance(player, HumanPlayer):
                    self.view.draw_board(self.status)
                    pygame.display.flip()

                    move = player.get_move(self.model)

                    if move is not None:
                        self.make_move(move)

            if self.model.is_terminal():
                winner = self.model.check_winner()

                if winner == 'Draw':
                    self.status = "Game over! It's a draw."
                else:
                    self.status = f"Game over! {winner} wins!"

            self.view.draw_board(self.status)
            pygame.display.flip()
            self.clock.tick(60)
            await asyncio.sleep(0)


async def main():
    player_b = HumanPlayer()
    player_w = MinimaxAgent(player='W', depth=3)

    game = OthelloGame(player_b, player_w)
    await game.run()


asyncio.run(main())
