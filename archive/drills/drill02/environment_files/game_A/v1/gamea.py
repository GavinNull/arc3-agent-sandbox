"""Synthetic test game for the Phase-0 harness (not a real ARC game).

Mechanics (test fixture only, allowed because it's a fixture, not agent logic):
- 2x2 color-9 player; 2x2 color-4 goal.
- ACTION1/2/3/4 = up/down/left/right by 2 cells.
- ACTION5 = no-op (completes without changing state).
- ACTION6 (click) = teleport player top-left to (y, x).
- Player fully covering the goal position -> next level (2 levels, then WIN).
"""

from arcengine import ARCBaseGame, Camera, GameAction, Level, Sprite


def _make_level(px, py, gx, gy):
    player = Sprite([[9, 9], [9, 9]], name="player", x=px, y=py, layer=1)
    goal = Sprite([[4, 4], [4, 4]], name="goal", x=gx, y=gy, layer=0)
    return Level(sprites=[player, goal], name="lvl")


class GameA(ARCBaseGame):
    def __init__(self, seed: int = 0):
        levels = [_make_level(10, 10, 20, 10), _make_level(30, 30, 30, 40)]
        super().__init__(
            game_id="game_A-v1",
            levels=levels,
            camera=Camera(background=0, letter_box=0),
            available_actions=[1, 2, 3, 4, 5, 6],
            seed=seed,
        )

    def step(self) -> None:
        action = self.action
        level = self.current_level
        player = level.get_sprites_by_name("player")[0]
        goal = level.get_sprites_by_name("goal")[0]
        aid = action.id
        if aid == GameAction.ACTION1:
            player.set_position(player.x, player.y - 2)
        elif aid == GameAction.ACTION2:
            player.set_position(player.x, player.y + 2)
        elif aid == GameAction.ACTION3:
            player.set_position(player.x - 2, player.y)
        elif aid == GameAction.ACTION4:
            player.set_position(player.x + 2, player.y)
        elif aid == GameAction.ACTION6:
            player.set_position(action.data.get("x", player.x),
                                action.data.get("y", player.y))
        # ACTION5 / RESET: no movement
        if player.x == goal.x and player.y == goal.y:
            self.next_level()
        self.complete_action()
