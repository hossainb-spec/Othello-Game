import asyncio

from agent import HumanPlayer, MinimaxAgent
from controller import OthelloGame


async def main():
    player_b = HumanPlayer()
    player_w = MinimaxAgent(player='W', depth=3)

    game = OthelloGame(player_b, player_w)
    await game.run()


if __name__ == "__main__":
    asyncio.run(main())
