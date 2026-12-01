from game import Game2048
from renderer import GameRenderer


def main():
    game = Game2048(size=4)
    renderer = GameRenderer(game, cell_size=100)
    renderer.run()


if __name__ == "__main__":
    main()