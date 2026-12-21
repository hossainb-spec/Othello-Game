import random
from math import inf


class HumanPlayer:
    def get_move(self, model):
        return None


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


class RandomAgent:
    def __init__(self, player):
        self.player = player

    def get_move(self, model):
        moves = model.get_valid_moves(self.player)

        if moves:
            return random.choice(moves)

        return None
