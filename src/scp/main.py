"""Entry point of the game."""

from scp.game import ScpGame


def main() -> None:
    """Create the game and run it."""
    game = ScpGame.create()
    game.start_game()


if __name__ == "__main__":
    main()
