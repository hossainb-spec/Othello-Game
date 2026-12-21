import asyncio
import pygame

from model import OthelloModel
from view import Othello
from agent import HumanPlayer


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
