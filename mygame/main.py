import pyxel
import random

TILE_SIZE = 16
MAP_W, MAP_H = 6, 6

class Game:
    def __init__(self):
        # 画面の初期化（少し広めにして文字を見やすくします）
        pyxel.init(MAP_W * TILE_SIZE, (MAP_H + 1) * TILE_SIZE, title="Clear Vector Tactics")
        
        self.turn_count = 0
        self.has_key = False
        self.game_clear = False
        
        # スタート（左下）とゴール（右上）の固定位置
        self.player_x = 0
        self.player_y = 5
        self.goal_x = 5
        self.goal_y = 0
        
        self.generate_valid_map()
        pyxel.run(self.update, self.draw)

    def generate_valid_map(self):
        while True:
            self.map_data = [0] * (MAP_W * MAP_H)
            self.map_data[self.player_y * MAP_W + self.player_x] = 3
            self.map_data[self.goal_y * MAP_W + self.goal_x] = 4
            
            self.place_random_tiles(tile_type=1, count=5) # 障害物
            self.place_random_tiles(tile_type=2, count=3) # トゲ
            self.place_random_tiles(tile_type=5, count=1) # 鍵
            
            if self.check_path():
                break
        self.place_enemy_randomly()

    def place_random_tiles(self, tile_type, count):
        placed = 0
        while placed < count:
            rx = random.randint(0, MAP_W - 1)
            ry = random.randint(0, MAP_H - 1)
            idx = ry * MAP_W + rx
            if self.map_data[idx] == 0:
                self.map_data[idx] = tile_type
                placed += 1

    def place_enemy_randomly(self):
        while True:
            rx = random.randint(0, MAP_W - 1)
            ry = random.randint(0, MAP_H - 1)
            idx = ry * MAP_W + rx
            if self.map_data[idx] == 0 and (rx != self.player_x or ry != self.player_y):
                self.enemy_x = rx
                self.enemy_y = ry
                break

    def check_path(self):
        key_idx = self.map_data.index(5)
        kx, ky = key_idx % MAP_W, key_idx // MAP_W
        if not self.has_route(self.player_x, self.player_y, kx, ky): return False
        if not self.has_route(kx, ky, self.goal_x, self.goal_y): return False
        return True

    def has_route(self, sx, sy, tx, ty):
        queue = [(sx, sy)]
        visited = set([(sx, sy)])
        while queue:
            cx, cy = queue.pop(0)
            if cx == tx and cy == ty: return True
            for dx, dy in [(-1,0), (1,0), (0,-1), (0,1)]:
                nx, ny = cx + dx, cy + dy
                if 0 <= nx < MAP_W and 0 <= ny < MAP_H:
                    if (nx, ny) not in visited and self.map_data[ny * MAP_W + nx] != 1:
                        visited.add((nx, ny))
                        queue.append((nx, ny))
        return False

    def update(self):
        if self.game_clear: return
        player_moved = False
        new_x, new_y = self.player_x, self.player_y
        
        if pyxel.btnp(pyxel.KEY_LEFT):  new_x -= 1
        if pyxel.btnp(pyxel.KEY_RIGHT): new_x += 1
        if pyxel.btnp(pyxel.KEY_UP):    new_y -= 1
        if pyxel.btnp(pyxel.KEY_DOWN):  new_y += 1
        
        if 0 <= new_x < MAP_W and 0 <= new_y < MAP_H:
            tile_index = new_y * MAP_W + new_x
            tile_type = self.map_data[tile_index]
            
            if tile_type != 1:
                if self.player_x != new_x or self.player_y != new_y:
                    self.player_x, self.player_y = new_x, new_y
                    player_moved = True
                    self.turn_count += 1
                    
                    if tile_type == 2: self.turn_count += 1
                    if tile_type == 5:
                        self.has_key = True
                        self.map_data[tile_index] = 0
                    elif tile_type == 4 and self.has_key:
                        self.game_clear = True

        if player_moved and not self.game_clear:
            self.enemy_move()
            if self.player_x == self.enemy_x and self.player_y == self.enemy_y:
                self.turn_count += 1

    def enemy_move(self):
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]
        random.shuffle(directions)
        for dx, dy in directions:
            ex = self.enemy_x + dx
            ey = self.enemy_y + dy
            if 0 <= ex < MAP_W and 0 <= ey < MAP_H:
                tile_index = ey * MAP_W + ex
                tile_type = self.map_data[tile_index]
                if tile_type != 1 and tile_type != 4:
                    self.enemy_x = ex
                    self.enemy_y = ey
                    break

    def draw(self):
        # 画面全体を暗いグレーでクリア
        pyxel.cls(0)
        
        # 画面上部のステータス表示
        pyxel.text(4, 5, f"TURN: {self.turn_count}", 7)
        if self.has_key:
            pyxel.text(60, 5, "KEY:[YES]", 10) # 鍵を持っていたら黄色で表示
        else:
            pyxel.text(60, 5, "KEY:[NO]", 13)

        offset_y = 16

        # 1. マップマスの描画
        for y in range(MAP_H):
            for x in range(MAP_W):
                tile_index = y * MAP_W + x
                tile_type = self.map_data[tile_index]
                scr_x = x * TILE_SIZE
                scr_y = y * TILE_SIZE + offset_y
                
                # ベタ塗りの明るい床（茶色ベース）を敷いてグリッドを見やすくする
                pyxel.rect(scr_x, scr_y, TILE_SIZE, TILE_SIZE, 4)
                pyxel.rectb(scr_x, scr_y, TILE_SIZE, TILE_SIZE, 13) # マスの枠線

                if tile_type == 1:
                    # 障害物：引き締まった濃いグレーのブロック
                    pyxel.rect(scr_x + 1, scr_y + 1, TILE_SIZE - 2, TILE_SIZE - 2, 5)
                    pyxel.rectb(scr_x + 1, scr_y + 1, TILE_SIZE - 2, TILE_SIZE - 2, 13)
                elif tile_type == 2:
                    # トゲマス：床の上に赤い「×」印を表示
                    pyxel.line(scr_x + 3, scr_y + 3, scr_x + 12, scr_y + 12, 8)
                    pyxel.line(scr_x + 12, scr_y + 3, scr_x + 3, scr_y + 12, 8)
                elif tile_type == 3:
                    # スタート：緑色の丸印
                    pyxel.circ(scr_x + 8, scr_y + 8, 4, 11)
                elif tile_type == 4:
                    # ゴール（扉）：紫色の四角いゲート枠
                    pyxel.rectb(scr_x + 3, scr_y + 2, TILE_SIZE - 6, TILE_SIZE - 4, 12)
                    pyxel.text(scr_x + 4, scr_y + 5, "G", 12)
                elif tile_type == 5:
                    # 鍵マス：黄色い「K」の文字
                    pyxel.text(scr_x + 6, scr_y + 5, "K", 10)

        # 2. 敵ユニットの描画（赤い怒りの角マーク「E」）
        px = self.enemy_x * TILE_SIZE
        py = self.enemy_y * TILE_SIZE + offset_y
        pyxel.rect(px + 2, py + 2, TILE_SIZE - 4, TILE_SIZE - 4, 8) # 赤い四角ベース
        pyxel.text(px + 6, py + 5, "E", 7) # 白い文字でEnemyのE

        # 3. 主人公ユニットの描画（爽快な青い丸「P」）
        plx = self.player_x * TILE_SIZE
        ply = self.player_y * TILE_SIZE + offset_y
        pyxel.circ(plx + 8, ply + 8, 6, 14) # 水色の丸ベース
        pyxel.text(plx + 6, ply + 5, "P", 0) # 黒い文字でPlayerのP

        # 4. クリア画面
        if self.game_clear:
            pyxel.rect(8, 26, 80, 40, 0)
            pyxel.rectb(8, 26, 80, 40, 10)
            pyxel.text(24, 34, "STAGE CLEAR!", 7)
            pyxel.text(20, 46, f"TOTAL TURN: {self.turn_count}", 10)
            pyxel.text(20, 56, "CONGRATULATIONS!", 11)
Game()