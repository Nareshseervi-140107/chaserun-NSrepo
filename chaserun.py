import heapq
import math
import arcade
BASE_WIDTH = 1920
BASE_HEIGHT = 1080
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
GAME_SCALE = min(WINDOW_WIDTH / BASE_WIDTH, WINDOW_HEIGHT / BASE_HEIGHT)
WIDTH = 1860 * GAME_SCALE
HEIGHT = 1000 * GAME_SCALE
WINDOW_TITLE = "chaser and runner"
SURVIVAL_TIME = 60.0
PLAYER1_SPEED = 10 * GAME_SCALE
PLAYER2_SPEED = 15 * GAME_SCALE
AI_SPEED = 7 * GAME_SCALE
OBSTACLE_RADIUS = 40 * GAME_SCALE
GRID_CELL_SIZE = 40 * GAME_SCALE
PLAY_LEFT = 30 * GAME_SCALE
PLAY_RIGHT = 1870 * GAME_SCALE
PLAY_BOTTOM = 70 * GAME_SCALE
PLAY_TOP = 1050 * GAME_SCALE
def find_path(start, goal, columns, rows, blocked):
    """Return an 8-way A* path from start to goal, or an empty list."""
    if start in blocked or goal in blocked:
        return []
    frontier = [(0.0, start)]
    came_from = {}
    cost_so_far = {start: 0.0}
    def heuristic(cell):
        dx = abs(cell[0] - goal[0])
        dy = abs(cell[1] - goal[1])
        return max(dx, dy) + (math.sqrt(2) - 1) * min(dx, dy)
    while frontier:
        _, current = heapq.heappop(frontier)
        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            path.reverse()
            return path
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                if dx == 0 and dy == 0:
                    continue
                neighbor = (current[0] + dx, current[1] + dy)
                if not (0 <= neighbor[0] < columns and 0 <= neighbor[1] < rows):
                    continue
                if neighbor in blocked:
                    continue
                if dx and dy:
                    if (current[0] + dx, current[1]) in blocked:
                        continue
                    if (current[0], current[1] + dy) in blocked:
                        continue
                step_cost = math.sqrt(2) if dx and dy else 1.0
                new_cost = cost_so_far[current] + step_cost
                if new_cost >= cost_so_far.get(neighbor, math.inf):
                    continue
                came_from[neighbor] = current
                cost_so_far[neighbor] = new_cost
                heapq.heappush(
                    frontier, (new_cost + heuristic(neighbor), neighbor)
                )
    return []
class GameView(arcade.Window):
    def __init__(self):
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)
        self.player_sprite1 = None
        self.player_sprite2 = None
        self.game_over = False
        self.single_player = True
        self.winner = None
        self.remaining_time = SURVIVAL_TIME
        self._pressed_keys = set()
    def on_update(self, delta_time):
        if self.game_over:
            return super().on_update(delta_time)
        if self.player_sprite1 is None or self.player_sprite2 is None:
            return super().on_update(delta_time)
        if self.single_player:
            self.ai_control(self.player_sprite2, self.player_sprite1)
        self.physics_player1.update()
        self.physics_player2.update()
        self.keep_in_rectangle(self.player_sprite1)
        self.keep_in_rectangle(self.player_sprite2)
        if arcade.check_for_collision(self.player_sprite1, self.player_sprite2):
            self.winner = "Chaser wins!"
            self.game_over = True
        else:
            self.remaining_time = max(0.0, self.remaining_time - delta_time)
            if self.remaining_time == 0:
                self.winner = "Runner wins!"
                self.game_over = True
        return super().on_update(delta_time)
    def setup(self):
        self.background_color = arcade.csscolor.BLACK
        self.player_sprite1 =  arcade.Sprite(
            ":resources:images/animated_characters/male_adventurer/"
            "maleAdventurer_idle.png",
            scale=GAME_SCALE,
        )
        self.player_sprite1.center_x = WINDOW_WIDTH / 2
        self.player_sprite1.center_y = WINDOW_HEIGHT / 1.35
        self.player_sprite2 = arcade.Sprite(
            ":resources:images/animated_characters/female_adventurer/"
            "femaleAdventurer_idle.png",
            scale=GAME_SCALE,
        )
        self.player_sprite2.center_x = WINDOW_WIDTH / 2
        self.player_sprite2.center_y = WINDOW_HEIGHT / 2.95
        self.player_sprite1.change_x = 0
        self.player_sprite1.change_y = 0
        self.player_sprite2.change_x = 0
        self.player_sprite2.change_y = 0
        self._pressed_keys.clear()

        self.obstacles = arcade.SpriteList()
        obstacle_positions = (
            (300 * GAME_SCALE, 250 * GAME_SCALE),
            (960 * GAME_SCALE, 200 * GAME_SCALE),
            (1600 * GAME_SCALE, 250 * GAME_SCALE),
            (300 * GAME_SCALE, 750 * GAME_SCALE),
            (960 * GAME_SCALE, 900 * GAME_SCALE),
            (1600 * GAME_SCALE, 750 * GAME_SCALE),
            (WINDOW_WIDTH / 2, WINDOW_HEIGHT / 2),
        )
        for center_x, center_y in obstacle_positions:
            self.obstacles.append(
                arcade.SpriteCircle(
                    OBSTACLE_RADIUS, arcade.color.RED, False, center_x, center_y
                )
            )

        self.physics_player1 = arcade.PhysicsEngineSimple(
            self.player_sprite1, self.obstacles
        )
        self.physics_player2 = arcade.PhysicsEngineSimple(
            self.player_sprite2, self.obstacles
        )
        self._build_navigation_grid()
        self.remaining_time = SURVIVAL_TIME
        self.winner = None
        self.game_over = False

    def on_draw(self):
        self.clear()
        if self.game_over:
            arcade.draw_text(
                self.winner or "GAME OVER",
                WINDOW_WIDTH / 2,
                WINDOW_HEIGHT / 2,
                arcade.color.WHITE,
                font_size=80 * GAME_SCALE,
                anchor_x="center",
                anchor_y="center",
            )
            arcade.draw_text(
                "Press ESC to restart",
                WINDOW_WIDTH / 2,
                WINDOW_HEIGHT / 2 - 70 * GAME_SCALE,
                arcade.color.WHITE,
                font_size=24 * GAME_SCALE,
                anchor_x="center",
                anchor_y="center",
            )
            return
        arcade.draw_lbwh_rectangle_outline(
            20 * GAME_SCALE,
            60 * GAME_SCALE,
            WIDTH,
            HEIGHT,
            arcade.color.RED,
            border_width=10 * GAME_SCALE,
        )
        arcade.draw_sprite(self.player_sprite1)
        arcade.draw_sprite(self.player_sprite2)
        self.obstacles.draw()
        arcade.draw_text(
            f"Time: {math.ceil(self.remaining_time)}",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT - 30 * GAME_SCALE,
            arcade.color.WHITE,
            font_size=24 * GAME_SCALE,
            anchor_x="center",
        )
    def on_key_press(self, symbol, modifiers):
        if symbol == arcade.key.ESCAPE:
            self.setup()
            return super().on_key_press(symbol, modifiers)
        if symbol == arcade.key.TAB:
            self.single_player = not self.single_player
            self._pressed_keys.clear()
            if self.player_sprite2 is not None:
                self.player_sprite2.change_x = 0
                self.player_sprite2.change_y = 0
            return super().on_key_press(symbol, modifiers)
        if symbol in (
            arcade.key.UP,
            arcade.key.DOWN,
            arcade.key.LEFT,
            arcade.key.RIGHT,
        ):
            self._pressed_keys.add(symbol)
            self._update_player_velocity(self.player_sprite1, PLAYER1_SPEED, False)
        elif not self.single_player and symbol in (
            arcade.key.W,
            arcade.key.S,
            arcade.key.A,
            arcade.key.D,
        ):
            self._pressed_keys.add(symbol)
            self._update_player_velocity(self.player_sprite2, PLAYER2_SPEED, True)
        return super().on_key_press(symbol, modifiers)
    def on_key_release(self, symbol, modifiers):
        self._pressed_keys.discard(symbol)
        if symbol in (
            arcade.key.UP,
            arcade.key.DOWN,
            arcade.key.LEFT,
            arcade.key.RIGHT,
        ):
            self._update_player_velocity(self.player_sprite1, PLAYER1_SPEED, False)
        elif symbol in (arcade.key.W, arcade.key.S, arcade.key.A, arcade.key.D):
            self._update_player_velocity(self.player_sprite2, PLAYER2_SPEED, True)
        return super().on_key_release(symbol, modifiers)
    def _update_player_velocity(self, sprite, speed, wasd):
        if sprite is None:
            return
        if wasd:
            left, right, down, up = (
                arcade.key.A,
                arcade.key.D,
                arcade.key.S,
                arcade.key.W,
            )
        else:
            left, right, down, up = (
                arcade.key.LEFT,
                arcade.key.RIGHT,
                arcade.key.DOWN,
                arcade.key.UP,
            )
        dx = int(right in self._pressed_keys) - int(left in self._pressed_keys)
        dy = int(up in self._pressed_keys) - int(down in self._pressed_keys)
        length = math.hypot(dx, dy)
        if length:
            dx /= length
            dy /= length
        sprite.change_x = dx * speed
        sprite.change_y = dy * speed
    def keep_in_rectangle(self, sprite):
        half_width = sprite.width / 2
        half_height = sprite.height / 2
        sprite.center_x = min(
            max(sprite.center_x, PLAY_LEFT + half_width), PLAY_RIGHT - half_width
        )
        sprite.center_y = min(
            max(sprite.center_y, PLAY_BOTTOM + half_height), PLAY_TOP - half_height
        )
    def _grid_position(self, sprite):
        half_width = sprite.width / 2
        half_height = sprite.height / 2
        min_x = PLAY_LEFT + half_width
        min_y = PLAY_BOTTOM + half_height
        max_x = PLAY_RIGHT - half_width
        max_y = PLAY_TOP - half_height
        columns = int((max_x - min_x) // GRID_CELL_SIZE) + 1
        rows = int((max_y - min_y) // GRID_CELL_SIZE) + 1
        return min_x, min_y, columns, rows
    def _build_navigation_grid(self):
        ai_sprite = self.player_sprite2
        if ai_sprite is None:
            raise RuntimeError("The computer player must be initialized first.")
        min_x, min_y, columns, rows = self._grid_position(ai_sprite)
        clearance = (
            OBSTACLE_RADIUS
            + math.hypot(ai_sprite.width / 2, ai_sprite.height / 2)
            + GRID_CELL_SIZE * 0.5
        )
        self.blocked_cells = set()
        for column in range(columns):
            world_x = min_x + column * GRID_CELL_SIZE
            for row in range(rows):
                world_y = min_y + row * GRID_CELL_SIZE
                for obstacle in self.obstacles:
                    if math.hypot(
                        world_x - obstacle.center_x, world_y - obstacle.center_y
                    ) < clearance:
                        self.blocked_cells.add((column, row))
                        break
        self.open_cells = [
            (column, row)
            for column in range(columns)
            for row in range(rows)
            if (column, row) not in self.blocked_cells
        ]
    def ai_control(self, ai_sprite, target_sprite, speed=AI_SPEED):
        min_x, min_y, columns, rows = self._grid_position(ai_sprite)
        blocked = self.blocked_cells
        def to_cell(sprite):
            column = round((sprite.center_x - min_x) / GRID_CELL_SIZE)
            row = round((sprite.center_y - min_y) / GRID_CELL_SIZE)
            return (
                min(max(column, 0), columns - 1),
                min(max(row, 0), rows - 1),
            )
        def nearest_open_cell(cell):
            return min(
                self.open_cells,
                key=lambda candidate: (
                    (candidate[0] - cell[0]) ** 2
                    + (candidate[1] - cell[1]) ** 2
                ),
                default=None,
            )
        start = nearest_open_cell(to_cell(ai_sprite))
        goal = nearest_open_cell(to_cell(target_sprite))
        if start is None or goal is None:
            ai_sprite.change_x = 0
            ai_sprite.change_y = 0
            return
        path = find_path(start, goal, columns, rows, blocked)
        if not path:
            ai_sprite.change_x = 0
            ai_sprite.change_y = 0
            return
        next_cell = path[1] if len(path) > 1 else path[0]
        target_x = min_x + next_cell[0] * GRID_CELL_SIZE
        target_y = min_y + next_cell[1] * GRID_CELL_SIZE
        if len(path) == 1:
            target_x = target_sprite.center_x
            target_y = target_sprite.center_y
        dx = target_x - ai_sprite.center_x
        dy = target_y - ai_sprite.center_y
        distance = math.hypot(dx, dy)
        if distance <= speed:
            ai_sprite.change_x = dx
            ai_sprite.change_y = dy
        elif distance:
            ai_sprite.change_x = dx / distance * speed
            ai_sprite.change_y = dy / distance * speed
        else:
            ai_sprite.change_x = 0
            ai_sprite.change_y = 0
def main():
    window = GameView()
    window.setup()
    arcade.run()
if __name__ == "__main__":
    main()
