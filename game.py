import random

class Game2048:
    def __init__(self, seed):
        self.seed = seed
        self.rng = random.Random(seed)
        self.board = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.move_count = 0
        self.won = False
        self.game_over = False
        self.history = []

        # Initial spawn of two tiles
        self._spawn_tile()
        self._spawn_tile()

    def _spawn_tile(self):
        empty_cells = [(r, c) for r in range(4) for c in range(4) if self.board[r][c] == 0]
        if not empty_cells:
            return

        r, c = self.rng.choice(empty_cells)
        # 90% probability of 2, 10% probability of 4
        value = 2 if self.rng.random() < 0.9 else 4
        self.board[r][c] = value

    def _slide_and_merge(self, line):
        # 1. Slide all tiles to the front (left)
        new_line = [tile for tile in line if tile != 0]

        # 2. Merge equal adjacent tiles
        merged_line = []
        skip = False
        for i in range(len(new_line)):
            if skip:
                skip = False
                continue
            if i + 1 < len(new_line) and new_line[i] == new_line[i+1]:
                merged_val = new_line[i] * 2
                merged_line.append(merged_val)
                self.score += merged_val
                skip = True
            else:
                merged_line.append(new_line[i])

        # 3. Pad with zeros to maintain length
        while len(merged_line) < 4:
            merged_line.append(0)

        return merged_line

    def move(self, direction):
        if self.game_over:
            return False, False # changed, success

        # Save original board to detect changes
        original_board = [row[:] for row in self.board]

        if direction == "left":
            for r in range(4):
                self.board[r] = self._slide_and_merge(self.board[r])
        elif direction == "right":
            for r in range(4):
                self.board[r] = self._slide_and_merge(self.board[r][::-1])[::-1]
        elif direction == "up":
            # Transpose, move left, transpose back
            self.board = [list(row) for row in zip(*self.board)]
            for r in range(4):
                self.board[r] = self._slide_and_merge(self.board[r])
            self.board = [list(row) for row in zip(*self.board)]
        elif direction == "down":
            # Transpose, move right, transpose back
            self.board = [list(row) for row in zip(*self.board)]
            for r in range(4):
                self.board[r] = self._slide_and_merge(self.board[r][::-1])[::-1]
            self.board = [list(row) for row in zip(*self.board)]
        else:
            raise ValueError("Invalid direction")

        changed = self.board != original_board

        if changed:
            self.move_count += 1
            self._spawn_tile()

        self._check_state()
        return changed, True

    def _check_state(self):
        # Check for win (2048)
        max_tile = 0
        for r in range(4):
            for c in range(4):
                max_tile = max(max_tile, self.board[r][c])

        if max_tile >= 2048:
            self.won = True

        # Check for game over
        # 1. Any empty cells?
        for r in range(4):
            for c in range(4):
                if self.board[r][c] == 0:
                    self.game_over = False
                    return

        # 2. Any adjacent merges possible?
        for r in range(4):
            for c in range(4):
                if c < 3 and self.board[r][c] == self.board[r][c+1]:
                    self.game_over = False
                    return
                if r < 3 and self.board[r][c] == self.board[r+1][c]:
                    self.game_over = False
                    return

        self.game_over = True

    def get_state(self):
        max_tile = 0
        for r in range(4):
            for c in range(4):
                max_tile = max(max_tile, self.board[r][c])

        return {
            "seed": self.seed,
            "board": self.board,
            "score": self.score,
            "move_count": self.move_count,
            "max_tile": max_tile,
            "won": self.won,
            "game_over": self.game_over
        }
