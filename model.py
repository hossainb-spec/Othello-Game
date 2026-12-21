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
                self._get_flips_in_direction(row, col, dr, dc, player)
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
