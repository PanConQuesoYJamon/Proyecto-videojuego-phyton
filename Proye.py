# ------------------ Importar librerías ------------------
import pygame
import sys
import math
import random
import time
import requests

# ------------------ Inicializar ------------------
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 645, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("La torre del destino")

# ------------------ Colores y fuente ------------------
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)  
GREEN  = (0, 255, 0) 
BLUE   = (0, 0, 255)  

font = pygame.font.Font(None, 36)
clock = pygame.time.Clock()

# ------------------ Tamaños y helper ------------------
PLAYER_SIZE = (64, 64)
CHAR_SELECT_SIZE = (90, 90)
ENEMY_SIZES = {
    "skeleton": (48, 48),
    "orc": (56, 56),
    "wizard": (56, 56),
}
# Tamaños y velocidades de proyectiles
PROJECTILE_SIZE = (18, 18)
MELEE_SIZE = (48, 48)
STAR_SIZE = (24, 24)
DASH_DISTANCE = 100
PROJECTILE_SPEED = 10
current_level = 0
MAX_LEVELS = 10  # Ahora son 10 niveles
level_transition = False
level_transition_start = 0
LEVEL_TRANSITION_TIME = 2000  # 2 segundos

# Helper para cargar y escalar imágenes
def load_image(path, size=None):
    img = pygame.image.load(path).convert_alpha()
    if size:
        img = pygame.transform.smoothscale(img, size)
    return img

# ------------------ Recursos ------------------
menu_bg      = load_image("fondos/menu.png", (WIDTH, HEIGHT))
select_bg    = load_image("fondos/select.png", (WIDTH, HEIGHT))
dungeon_bg   = load_image("fondos/fondo.png", (WIDTH, HEIGHT))
game_over_bg = load_image("fondos/game_over.png", (WIDTH, HEIGHT))
trans_bg      = load_image("fondos/trans.png", (WIDTH, HEIGHT))
boss_bg  = load_image("fondos/fondo_boss.png", (WIDTH, HEIGHT))

# ------------------ Música ------------------
MUSIC_PATHS = {
    "intro": "music/intro.mp3",
    "dungeon": "music/dungeon.mp3",
    "boss": "music/boss.mp3",
    "end": "music/end.mp3",
    "game_over": "music/game_over.mp3"
}
current_music = None

# ------------------ Sonidos SFX ------------------
sfx = {
    "item": pygame.mixer.Sound("sfx/item.wav"),
    "p_hurt": pygame.mixer.Sound("sfx/p_hurt.wav"),
    "ene_hurt": pygame.mixer.Sound("sfx/ene_hurt.wav"),
    "boss_entry": pygame.mixer.Sound("sfx/boss_entry.wav"),
    "boss_hurt": pygame.mixer.Sound("sfx/boss_hurt.wav"),
}

# Función para reproducir efectos de sonido
def play_sfx(name):
    if name in sfx:
        sfx[name].play()

# Función para reproducir música de fondo
def play_music(name, loop=True):
    global current_music
    path = MUSIC_PATHS.get(name)
    if path and current_music != name:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(path)
        pygame.mixer.music.play(-1 if loop else 0)
        current_music = name

# ------------------ La vida del HUD ------------------
star_img = load_image("objetos/star.png", STAR_SIZE)

# ------------------ Cargar ítems ------------------
item_images = {
    "star":    load_image("objetos/star.png", (32, 32)), # vida extra
    "clock":   load_image("objetos/clock.png", (32, 32)), # pausa enemigos
    "heart":   load_image("objetos/heart.png", (32, 32)), # cura completa
    "defup":   load_image("objetos/defup.png", (32, 32)), # defensa arriba
    "atkup":   load_image("objetos/atkup.png", (32, 32)), # ataque arriba
    "speedup": load_image("objetos/speedup.png", (32, 32)), # velocidad arriba
    "gato":    load_image("objetos/gato.png", (32, 32)), # invencibilidad
}

items = []  # lista de objetos en pantalla

# ------------------ Cargar personajes ------------------
characters_game   = [
    load_image("personajes/knight.png", PLAYER_SIZE), # Knight
    load_image("personajes/warrior.png", PLAYER_SIZE), # Warrior
    load_image("personajes/archer.png", PLAYER_SIZE), # Archer
    load_image("personajes/bandit.png", PLAYER_SIZE), # Bandit
    load_image("personajes/juan.png", PLAYER_SIZE), # Juan
]

# Personajes para selección
characters_select = [pygame.transform.smoothscale(s, CHAR_SELECT_SIZE) for s in characters_game]
# imágenes de proyectiles
arrow_img  = load_image("personajes/arrow.png") 
knife_img  = load_image("personajes/knife.png")
sword_img  = load_image("personajes/sword.png")
hammer_img = load_image("personajes/hammer.png")

# imagen del jefe final
boss_img = load_image("enemigos/bossf.png", (120, 120))

# imágenes de proyectiles enemigos
fireball_img = load_image("enemigos/fireball.png", PROJECTILE_SIZE)
projectile_image = load_image("enemigos/darkball.png", PROJECTILE_SIZE)

# ------------------ Cargar enemigos ------------------
enemy_images = {
    "skeleton": load_image("enemigos/sans.png", ENEMY_SIZES["skeleton"]),
    "orc":      load_image("enemigos/orc.png", ENEMY_SIZES["orc"]),
    "wizard":   load_image("enemigos/wiz.png", ENEMY_SIZES["wizard"]),
}

# ------------------ Estados ------------------
STATE_MENU     = 0
STATE_NICKNAME = 1
STATE_SELECT   = 2
STATE_GAME     = 3
STATE_GAMEOVER = 4

state = STATE_MENU
nickname = ""
selected_char = None

# ------------------ Variables del juego ------------------
# Stats de personajes: hp, damage, speed
character_stats = [
    {"hp": 10, "damage": 2, "speed": 5}, # Knight
    {"hp": 15, "damage": 4, "speed": 3}, # Warrior
    {"hp": 7,  "damage": 3, "speed": 6}, # Archer
    {"hp": 7,  "damage": 2, "speed": 5}, # Bandit
    {"hp": 5,  "damage": 1, "speed": 7}, # Juan
]

player_hp = 0
player_max_hp = 0
player_damage = 0
player_speed = 0
player_lives = 3
player_score = 0

# ------------------ Variables de efectos ------------------
effect_timers = {
    "defup": 0,
    "atkup": 0,
    "speedup": 0,
    "clock": 0,
    "gato": 0,
}

# ------------------ Variables del jugador ------------------
player_pos = [WIDTH//2 - PLAYER_SIZE[0]//2, HEIGHT//2 - PLAYER_SIZE[1]//2]
player_dir = "RIGHT"

projectiles = []
enemies = []
game_over_start = None
victory = False
victory_start = None
score_saved = False

# ------------------ INVULNERABILIDAD ------------------
player_invulnerable = False
player_invuln_end = 0
juan_dashing = False

# ------------------ Función para dañar al jugador ------------------
def damage_player(amount):
    global player_hp, player_invulnerable, player_invuln_end
    if not player_invulnerable:
        player_hp -= amount
        duration = 2.0 if selected_char == 4 else 1.0
        player_invulnerable = True
        player_invuln_end = time.time() + duration
        play_sfx("ene_hurt")

# ------------------ Clase Projectile ------------------
class Projectile:
    def __init__(self, x, y, dx, dy, image, damage=1, lifetime=None, size=None, enemy=False):
        self.dx = dx
        self.dy = dy
        self.damage = damage
        self.spawn_time = time.time()
        self.lifetime = lifetime
        self.enemy = enemy

        if dx == 0 and dy == 0:
            rotated = image
        else:
            angle = -math.degrees(math.atan2(dy, dx))
            rotated = pygame.transform.rotate(image, angle)

        final_size = size if size is not None else PROJECTILE_SIZE
        self.image = pygame.transform.smoothscale(rotated, final_size)
        self.rect = self.image.get_rect(center=(x, y))

# ------------------ Métodos del proyectil ------------------
# Actualizar posición
    def update(self):
        self.rect.x += self.dx
        self.rect.y += self.dy
# Dibujar en pantalla
    def draw(self, surface):
        surface.blit(self.image, self.rect)
# Verificar si expiró
    def expired(self):
        if self.lifetime is None:
            return False
        return (time.time() - self.spawn_time) > self.lifetime

# ------------------ Clase Enemy ------------------
class Enemy:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.x = x
        self.y = y
        self.hit = False
        self.hit_timer = 0

        # Stats según tipo
        if kind == "skeleton":
            self.hp, self.damage, self.speed = 3, 1, 2.0
            self.image = enemy_images["skeleton"]
        elif kind == "orc":
            self.hp, self.damage, self.speed = 6, 2, 1.2
            self.image = enemy_images["orc"]
        elif kind == "wizard":
            self.hp, self.damage, self.speed = 4, 2, 0
            self.image = enemy_images["wizard"]
            self.shoot_timer = 0
        elif kind == "boss":   
            self.hp, self.damage, self.speed = 50, 5, 1.2
            self.image = boss_img

        self.rect = self.image.get_rect(center=(x, y))

# ------------------ Métodos del enemigo ------------------
    def update(self, player_center, clock_active=False):
        if clock_active:
            return

        # Movimiento básico hacia el jugador
        if self.kind in ["skeleton", "orc"]:
            dx, dy = player_center[0]-self.x, player_center[1]-self.y
            dist = math.hypot(dx, dy)
            if dist != 0:
                dxn, dyn = dx/dist, dy/dist
                self.x += dxn * self.speed
                self.y += dyn * self.speed
        # Disparo del mago
        elif self.kind == "wizard":
            self.shoot_timer += 1
            if self.shoot_timer > 90:
                self.shoot_timer = 0
                dx, dy = player_center[0] - self.x, player_center[1] - self.y
                dist = math.hypot(dx, dy)
                if dist != 0:
                    dxn, dyn = dx/dist, dy/dist
                    projectiles.append(Projectile(self.x, self.y, dxn * 5, dyn * 5, projectile_image, damage=1, enemy=True))

        # Manejar efecto de golpe
        if self.hit_timer > 0:
            self.hit_timer -= 1
            if self.hit_timer <= 0:
                self.hit = False

        self.rect.center = (self.x, self.y)
    # Dibujar en pantalla
    def draw(self, surface):
        if self.hit:
            temp = self.image.copy()
            temp.fill((255, 0, 0), special_flags=pygame.BLEND_RGB_ADD)
            surface.blit(temp, self.rect)
        else:
            surface.blit(self.image, self.rect)
    # Ser golpeado por el jugador
    def hit_by(self, damage):
        self.hp -= damage
        self.hit = True
        self.hit_timer = 10
        play_sfx("p_hurt")

# ------------------ Clase del Boss Final ------------------
class Boss(Enemy):
    def __init__(self):
        x = WIDTH // 2
        y = -60  # empieza fuera de pantalla
        self.image = boss_img
        super().__init__("boss", x, y)
        self.hp = 50
        self.damage = 5
        self.speed = 1.2
        self.image = boss_img
        self.shoot_timer = 0

    # Ser golpeado por el jugador
    def hit_by(self, damage):
        self.hp -= damage
        self.hit = True
        self.hit_timer = 10
        play_sfx("boss_hurt")

    # Actualizar posición y disparo
    def update(self, player_center, clock_active=False):
        if clock_active:
            return

        # Bajar hasta posición central
        target_y = HEIGHT // 3
        if self.y < target_y:
            self.y += self.speed

        # Disparo aleatorio de fireball
        self.shoot_timer += 1
        if self.shoot_timer > 30:
            self.shoot_timer = 0
            if random.random() < 0.4:
                dx, dy = player_center[0] - self.x, player_center[1] - self.y
                dist = math.hypot(dx, dy)
                if dist != 0:
                    dxn, dyn = dx / dist, dy / dist
                    projectiles.append(
                        Projectile(self.x, self.y, dxn*6, dyn*6, fireball_img, damage=self.damage, enemy=True)
                    )

        self.rect.center = (self.x, self.y)

# ------------------ Clase Item ------------------
class Item:
    def __init__(self, kind, x, y):
        self.kind = kind
        self.image = item_images[kind]
        self.rect = self.image.get_rect(center=(x, y))
        self.spawn_time = time.time()

# ------------------ Métodos del ítem ------------------
# Dibujar en pantalla
    def draw(self, surface):
        surface.blit(self.image, self.rect)
# Verificar si expiró
    def expired(self):
        return (time.time() - self.spawn_time) > 8

# ------------------ Conexión con API ------------------
# Guardar puntaje en la base de datos
def save_score(nickname, score, level, finished):
    url = "http://localhost/proye1/save_score.php"
    data = {
        "nickname": nickname,
        "score": score,
        "level": level,
        "finished": "yes" if finished else "no"
    }
    try:
        r = requests.post(url, data=data)
        if r.text.strip() == "OK":
            print("✅ Puntaje guardado en la BD")
        else:
            print("⚠️ Error al guardar:", r.text)
    except Exception as e:
        print("❌ No se pudo conectar al servidor:", e)

# ------------------ Utils ------------------
def spawn_level(level):
    enemies.clear()
    # Si ya hay victoria, no generar enemigos ni jefe
    global victory
    if victory:
        return
    if level < MAX_LEVELS - 1:  # niveles normales (0-8)
        for i in range(level + 2):
            kind = random.choice(["skeleton", "orc", "wizard"])
            x = random.randint(50, WIDTH-50)
            y = random.randint(100, HEIGHT-50)
            enemies.append(Enemy(kind, x, y))
        # Música de mazmorra para niveles normales
        play_music("dungeon")
    # Nivel del jefe (nivel 10, índice 9)
    elif level == MAX_LEVELS - 1:
        enemies.append(Boss())
        # Música de jefe para el último nivel
        play_music("boss")
        play_sfx("boss_entry")

# ------------------ Resetear jugador ------------------
# Reiniciar stats del jugador
def reset_player():
    global player_hp, player_max_hp, player_damage, player_speed, player_pos, player_invulnerable
    stats = character_stats[selected_char]
    player_hp = stats["hp"]
    player_max_hp = stats["hp"]
    player_damage = stats["damage"]
    player_speed = stats["speed"]
    player_pos = [WIDTH//2 - PLAYER_SIZE[0]//2, HEIGHT//2 - PLAYER_SIZE[1]//2]
    player_invulnerable = False

# ------------------ Aplicar ítem ------------------
# Aplicar efecto del ítem recogido
def apply_item(kind):
    global player_lives, player_hp, player_damage, player_speed, player_invulnerable, player_invuln_end
    # Aplicar efecto según tipo
    if kind == "star": # vida extra
        if player_lives < 5:
            player_lives += 1
    elif kind == "heart": # cura completa
        player_hp = player_max_hp
    elif kind == "clock": # pausa enemigos
        effect_timers["clock"] = time.time() + 5
    elif kind == "defup": # más defensa
        effect_timers["defup"] = time.time() + 10
    elif kind == "atkup": # más ataque
        effect_timers["atkup"] = time.time() + 10
    elif kind == "speedup": # más velocidad
        effect_timers["speedup"] = time.time() + 10
    elif kind == "gato": # invencibilidad
        effect_timers["gato"] = time.time() + 5
        player_invulnerable = True
        player_invuln_end = time.time() + 5
    play_sfx("item")

# ------------------ Soltar ítem ------------------
# Probabilidad de soltar un ítem al morir
def drop_item(x, y):
    if random.random() < 0.25:
        kind = random.choice(list(item_images.keys()))
        items.append(Item(kind, x, y))

# ------------------ HUD ------------------
def draw_hud():
    # Dibujar nickname
    name_text = font.render(f"{nickname}", True, RED)
    screen.blit(name_text, (10, 10))
    # Dibujar HP
    hp_text = font.render(f"HP: {player_hp}/{player_max_hp}", True, BLUE)
    screen.blit(hp_text, (10, 50))
    # Dibujar vidas
    for i in range(player_lives):
        screen.blit(star_img, (10 + i * (STAR_SIZE[0] + 4), 90))
    # Dibujar puntuación
    score_text = font.render(f"Score: {player_score}", True, YELLOW)
    screen.blit(score_text, (WIDTH - 200, 10))
    # Dibujar nivel
    level_text = font.render(f"Nivel: {current_level + 1}", True, GREEN)
    screen.blit(level_text, (WIDTH//2 - level_text.get_width()//2, 10))
    # Dibujar efectos activos
    effects = []
    if effect_timers["defup"] > time.time():
        effects.append("Def Up")
    if effect_timers["atkup"] > time.time():
        effects.append("Atk Up")
    if effect_timers["speedup"] > time.time():
        effects.append("Speed Up")
    if effect_timers["clock"] > time.time():
        effects.append("Clock")
    if effect_timers["gato"] > time.time():
        effects.append("Invencible")

    if effects:
        effects_text = font.render("Efectos: " + ", ".join(effects), True, WHITE)
        screen.blit(effects_text, (WIDTH//2 - effects_text.get_width()//2, 50))

# ------------------ Inicio ------------------
running = True
spawn_level(current_level)

# Iniciar con música de intro
play_music("intro")

while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        # --- Manejo de estados ---
        if state == STATE_MENU:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN:
                state = STATE_NICKNAME
                # La música de intro sigue sonando

        # --- Manejo de estados ---
        elif state == STATE_NICKNAME: # Ingresar nickname
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_RETURN and nickname != "":
                    state = STATE_SELECT
                    # La música de intro sigue sonando
                elif event.key == pygame.K_BACKSPACE:
                    nickname = nickname[:-1]
                elif event.unicode.isprintable():
                    nickname += event.unicode

        elif state == STATE_SELECT: # Selección de personaje
            if event.type == pygame.KEYDOWN:
                if event.key in [pygame.K_1, pygame.K_2, pygame.K_3, pygame.K_4, pygame.K_5]:
                    selected_char = int(event.key - pygame.K_1)
                    reset_player()
                    state = STATE_GAME
                    # Al empezar el juego, cambiar a música apropiada según el nivel
                    if current_level == MAX_LEVELS - 1:
                        play_music("boss")
                    else:
                        play_music("dungeon")

        # --- Manejo de eventos en el juego ---
        elif state == STATE_GAME:
            # Si hay victoria, solo manejar eventos de salida
            if victory:
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    running = False
            elif event.type == pygame.KEYDOWN and selected_char is not None:
                if event.key == pygame.K_SPACE:
                    player_surf = characters_game[selected_char]
                    player_rect = player_surf.get_rect(topleft=(player_pos[0], player_pos[1]))
                    center_x, center_y = player_rect.center
                    offx, offy = player_rect.width // 2, player_rect.height // 2
                    dx = dy = 0
                    spawn_x, spawn_y = center_x, center_y

                    #  Determinar dirección y velocidad del proyectil
                    if player_dir == "RIGHT":
                        dx, dy = PROJECTILE_SPEED, 0
                        spawn_x = center_x + offx
                    elif player_dir == "LEFT":
                        dx, dy = -PROJECTILE_SPEED, 0
                        spawn_x = center_x - offx
                    elif player_dir == "UP":
                        dx, dy = 0, -PROJECTILE_SPEED
                        spawn_y = center_y - offy
                    elif player_dir == "DOWN":
                        dx, dy = 0, PROJECTILE_SPEED
                        spawn_y = center_y + offy

                    # Crear proyectil según personaje
                    if selected_char == 2:
                        projectiles.append(Projectile(spawn_x, spawn_y, dx, dy, arrow_img, damage=player_damage))
                    elif selected_char == 3:
                        projectiles.append(Projectile(spawn_x, spawn_y, dx, dy, knife_img, damage=player_damage))
                    elif selected_char == 0:
                        projectiles.append(Projectile(spawn_x, spawn_y, 0, 0, sword_img, damage=player_damage, lifetime=0.18, size=MELEE_SIZE))
                    elif selected_char == 1:
                        projectiles.append(Projectile(spawn_x, spawn_y, 0, 0, hammer_img, damage=player_damage, lifetime=0.28, size=MELEE_SIZE))
                    elif selected_char == 4:  # Juan dash
                        if player_dir == "RIGHT":
                            player_pos[0] += DASH_DISTANCE
                        elif player_dir == "LEFT":
                            player_pos[0] -= DASH_DISTANCE
                        elif player_dir == "UP":
                            player_pos[1] -= DASH_DISTANCE
                        elif player_dir == "DOWN":
                            player_pos[1] += DASH_DISTANCE

                        temp_rect = player_surf.get_rect(topleft=(player_pos[0], player_pos[1]))
                        temp_rect.clamp_ip(screen.get_rect())
                        player_pos[0], player_pos[1] = temp_rect.topleft

                        # Golpear enemigos en el camino
                        for e in enemies[:]:
                            if e.rect.colliderect(temp_rect):
                                e.hit_by(player_damage)
                                if e.hp <= 0:
                                    drop_item(e.x, e.y)
                                    if e.kind == "skeleton":
                                        player_score += 100
                                    elif e.kind == "orc":
                                        player_score += 200
                                    elif e.kind == "wizard":
                                        player_score += 300
                                    if e.kind == "boss":
                                        player_score += 1000
                                        victory = True
                                        victory_start = pygame.time.get_ticks()
                                        play_music("end")  # Música de victoria
                                    enemies.remove(e)

                        # Invulnerabilidad breve durante el dash
                        juan_dashing = True
                        player_invulnerable = True
                        player_invuln_end = time.time() + 1.0

    # ------------------ Movimiento del jugador ------------------
    if state == STATE_GAME:
        # MANEJAR VICTORIA PRIMERO
        if victory:
            screen.blit(load_image("fondos/end.png", (WIDTH, HEIGHT)), (0,0))
            text = font.render("¡FELICITACIONES! Has vencido al jefe", True, WHITE)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))
            final_score_text = font.render(f"Puntuación Final: {player_score}", True, WHITE)
            screen.blit(final_score_text, (WIDTH//2 - final_score_text.get_width()//2, HEIGHT//2))
            restart_text = font.render("Presiona ESC para salir", True, WHITE)
            screen.blit(restart_text, (WIDTH//2 - restart_text.get_width()//2, HEIGHT//2 + 50))
            pygame.display.flip()

            if not score_saved:
                save_score(nickname, player_score, current_level + 1, True)
                score_saved = True

            continue  # Saltar todo el resto del loop

        # ---- Pantalla de transición ----
        if level_transition:
            screen.blit(trans_bg, (0, 0))
            text = font.render(f"Nivel {current_level + 1} completado!", True, WHITE)
            screen.blit(text, (WIDTH//2 - text.get_width()//2, HEIGHT//2 - 50))
            pygame.display.flip()
            if pygame.time.get_ticks() - level_transition_start > LEVEL_TRANSITION_TIME:
                level_transition = False
                current_level += 1
                if current_level >= MAX_LEVELS:
                    current_level = MAX_LEVELS - 1
                spawn_level(current_level)
            continue  # saltar resto del loop durante transición

        # Manejar entrada de movimiento 
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            player_pos[0] -= player_speed
            player_dir = "LEFT"
        if keys[pygame.K_RIGHT]:
            player_pos[0] += player_speed
            player_dir = "RIGHT"
        if keys[pygame.K_UP]:
            player_pos[1] -= player_speed
            player_dir = "UP"
        if keys[pygame.K_DOWN]:
            player_pos[1] += player_speed
            player_dir = "DOWN"

        # Mantener dentro de los límites de la pantalla
        player_surf = characters_game[selected_char]
        player_rect = player_surf.get_rect(topleft=(player_pos[0], player_pos[1]))
        player_rect.clamp_ip(screen.get_rect())
        player_pos[0], player_pos[1] = player_rect.topleft

        # ------------------ Efectos activos ------------------
        atk_mult = 2 if effect_timers["atkup"] > time.time() else 1 # ataque x2
        spd_bonus = 3 if effect_timers["speedup"] > time.time() else 0 # +3 velocidad
        clock_active = effect_timers["clock"] > time.time() # pausa enemigos

        player_damage = character_stats[selected_char]["damage"] * atk_mult # ataque modificado
        player_speed = character_stats[selected_char]["speed"] + spd_bonus # velocidad modificada

        # ------------------ Dibujar fondo ------------------
        if current_level == MAX_LEVELS - 1:
            screen.blit(boss_bg, (0, 0))# fondo del jefe
        else:
            screen.blit(dungeon_bg, (0, 0))# fondo normal

        # ------------------ Actualizar enemigos ------------------
        for enemy in enemies[:]:
            enemy.update(player_rect.center, clock_active)
            if enemy.rect.colliderect(player_rect):
                if not (selected_char == 4 and juan_dashing):
                    damage_player(enemy.damage) # dañar jugador
                if enemy.hp <= 0: # enemigo muerto
                    drop_item(enemy.x, enemy.y)
                    if enemy.kind == "skeleton":
                        player_score += 100 # puntos
                    elif enemy.kind == "orc":
                        player_score += 200 # puntos
                    elif enemy.kind == "wizard":
                        player_score += 300 # puntos
                    elif enemy.kind == "boss":
                        player_score += 1000 # puntos
                        victory = True
                        victory_start = pygame.time.get_ticks()
                        play_music("end")  # Música de victoria
                    enemies.remove(enemy)
                    continue
            else:
                enemy.draw(screen)

        # ------------------ Detectar fin de nivel ------------------
        if not enemies and not level_transition and not victory and current_level < MAX_LEVELS - 1:
            level_transition = True
            level_transition_start = pygame.time.get_ticks()

        # ------------------ Actualizar y dibujar proyectiles ------------------
        for p in projectiles[:]:
            p.update()
            p.draw(screen)
            # Colisión proyectil - bordes pantalla o expirado
            if not screen.get_rect().colliderect(p.rect) or p.expired():
                projectiles.remove(p)
                continue
            # Colisión proyectil enemigo - jugador
            if p.enemy:
                if p.rect.colliderect(player_rect):
                    if not (selected_char == 4 and juan_dashing):
                        damage_player(p.damage)
                    if p in projectiles:
                        projectiles.remove(p)
            # Colisión proyectil jugador - enemigo
            else:
                for e in enemies[:]:
                    if p.rect.colliderect(e.rect):
                        e.hit_by(p.damage)
                        if e.hp <= 0:
                            drop_item(e.x, e.y)
                            if e.kind == "skeleton":
                                player_score += 100
                            elif e.kind == "orc":
                                player_score += 200
                            elif e.kind == "wizard":
                                player_score += 300
                            elif e.kind == "boss":
                                player_score += 1000
                                victory = True
                                victory_start = pygame.time.get_ticks()
                                play_music("end")  # Música de victoria
                            enemies.remove(e)
                        if p in projectiles:
                            projectiles.remove(p)
                        break

        # ------------------ Dibujar jugador ------------------
        if player_invulnerable:
            temp = player_surf.copy()
            temp.fill((255, 255, 255, 100), special_flags=pygame.BLEND_RGBA_MULT)
            screen.blit(temp, player_rect)
        else:
            screen.blit(player_surf, player_rect)

        # ------------------ Colisión con ítems ------------------
        for item in items[:]:
            if item.rect.colliderect(player_rect):
                apply_item(item.kind)
                items.remove(item)
            elif item.expired():
                items.remove(item)
        
        for item in items:
            item.draw(screen) # dibujar ítem

        # ------------------ Actualizar invulnerabilidad ------------------
        if player_invulnerable and time.time() > player_invuln_end:
            player_invulnerable = False
            juan_dashing = False

        draw_hud()

        if player_hp <= 0:
            player_lives -= 1
            if player_lives <= 0:
                state = STATE_GAMEOVER
                game_over_start = pygame.time.get_ticks()
                play_music("game_over")  # Música de game over
            else:
                reset_player()

    # ------------------ Dibujar estados ------------------
    if state == STATE_MENU: # Menú principal
        screen.blit(menu_bg, (0, 0))
        text = font.render("LA TORRE DEL DESTINO", True, YELLOW)
        screen.blit(text, (175, 200))
        text = font.render("Presiona ENTER para empezar", True, WHITE)
        screen.blit(text, (140, 500))

    elif state == STATE_NICKNAME: # Ingresar nickname
        screen.blit(menu_bg, (0, 0))
        text = font.render("Escribe tu nickname:", True, YELLOW)
        screen.blit(text, (200, 200))
        nick_text = font.render(nickname, True, YELLOW)
        screen.blit(nick_text, (150, 300))

    elif state == STATE_SELECT: # Selección de personaje
        screen.blit(select_bg, (0, 0))
        for i, char in enumerate(characters_select):
            screen.blit(char, (90 + i * 100, 300))
        text = font.render("Selecciona con teclas 1-5", True, BLACK)
        screen.blit(text, (175, 100))

    elif state == STATE_GAMEOVER: # Pantalla de game over
        screen.blit(game_over_bg, (0, 0))
        game_over_text = font.render("FIN DEL JUEGO", True, RED)
        screen.blit(game_over_text, (WIDTH//2 - 100, HEIGHT//2 - 50))
        score_text = font.render(f"Puntos: {player_score}", True, BLUE)
        screen.blit(score_text, (WIDTH//2 - 80, HEIGHT//2 + 100))

        # Guardar puntaje una vez
        if not score_saved:
            save_score(nickname, player_score, current_level + 1, False)
            score_saved = True

        # Salir después de 7 segundos
        if game_over_start and pygame.time.get_ticks() - game_over_start > 7000:
            running = False

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
sys.exit()