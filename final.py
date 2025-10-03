import pygame, random

pygame.init()
SCREEN_WIDTH, SCREEN_HEIGHT = 700, 500
SCREEN = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Perjuangan Sebuah Kapal")

# Background & Musik
background = pygame.transform.scale(pygame.image.load("galaxy.jpg"), (SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.mixer.init()
pygame.mixer.music.load("poppip.mp3.mp3")
pygame.mixer.music.play(-1)
suara_dor = pygame.mixer.Sound("dor.mp3")

# Font & Variabel
FONT1 = pygame.font.SysFont("comicsansms", 40, bold=True)
nilai, lewat, darah_pemain, level, total_kill = 0, 0, 100, 1, 0
jumlah_peluru = 20
boss_active, boss_killed = False, False
boss, powerup_aktif, powerup_timer = None, False, 0
grup_peluru = pygame.sprite.Group()
grup_musuh = pygame.sprite.Group()
grup_peluru_boss = pygame.sprite.Group()
grup_powerup = pygame.sprite.Group()
grup_reload = pygame.sprite.Group()
grup_halangan = pygame.sprite.Group()
GAME_ON, game_over = True, False
FPS = pygame.time.Clock()
tembak, cooldown, damage_cooldown = False, 0, 0
spawn_timer, spawn_interval, max_musuh_aktif = 0, 120, 9

# Fungsi power-up dan reset
def aktifkan_powerup():
    global powerup_aktif, powerup_timer
    powerup_aktif, powerup_timer = True, 1200

def reset_game():
    global nilai, lewat, level, total_kill, boss_active, boss_killed
    global darah_pemain, grup_musuh, grup_peluru, grup_peluru_boss, boss
    global powerup_aktif, powerup_timer, grup_powerup, game_over, damage_cooldown, spawn_timer
    global jumlah_peluru, grup_reload
    nilai, lewat, level, total_kill = 0, 0, 1, 0
    boss_active, boss_killed = False, False
    darah_pemain, powerup_aktif, powerup_timer = 100, False, 0
    jumlah_peluru = 20
    grup_musuh.empty(), grup_peluru.empty(), grup_peluru_boss.empty()
    grup_powerup.empty(), grup_reload.empty()
    boss, game_over, damage_cooldown, spawn_timer = None, False, 0, 0
    PEMAIN1.rect.centerx, PEMAIN1.rect.bottom = SCREEN_WIDTH // 2, SCREEN_HEIGHT - 20

def render_text_outline(text, font, color, outline, x, y):
    for dx, dy in [(-2,0),(2,0),(0,-2),(0,2)]:
        SCREEN.blit(font.render(text, True, outline), (x+dx, y+dy))
    SCREEN.blit(font.render(text, True, color), (x, y))

# Kelas dasar sprite
class GameSprite(pygame.sprite.Sprite):
    def __init__(self, img, x, y, w, h, speed):
        super().__init__()
        self.image = pygame.transform.scale(pygame.image.load(img), (w, h))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = speed
        self.kecepatan = speed
    def draw(self): SCREEN.blit(self.image, self.rect)

class Bullet(GameSprite):
    def update(self):
        self.rect.y -= self.kecepatan
        if self.rect.y < -100: self.kill()

class BulletBoss(GameSprite):
    def __init__(self, x, y): super().__init__("faya.png", x, y, 15, 30, 7)
    def update(self):
        self.rect.y += self.kecepatan
        if self.rect.y > SCREEN_HEIGHT: self.kill()

class PowerUp(GameSprite):
    def __init__(self, x, y): super().__init__("power up.png", x, y, 40, 40, 4)
    def update(self):
        self.rect.y += self.kecepatan
        if self.rect.y > SCREEN_HEIGHT: self.kill()

class PowerUpReload(GameSprite):
    def __init__(self, x, y): super().__init__("powerup.png", x, y, 40, 40, 3)
    def update(self):
        self.rect.y += self.kecepatan
        if self.rect.y > SCREEN_HEIGHT: self.kill()

class Halangan(GameSprite):
    def __init__(self, x, y): super().__init__("asteroid.png", x, y, 80, 80, 0)

class Player(GameSprite):
    def update(self):
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_a] or keys[pygame.K_LEFT]) and self.rect.x > 0: self.rect.x -= self.speed
        if (keys[pygame.K_d] or keys[pygame.K_RIGHT]) and self.rect.x < SCREEN_WIDTH - self.rect.width: self.rect.x += self.speed
    def tembak(self):
        global jumlah_peluru
        if jumlah_peluru <= 0: return
        if powerup_aktif:
            grup_peluru.add(Bullet("peluru2.png", self.rect.centerx-25, self.rect.top, 20, 40, 10),
                            Bullet("peluru2.png", self.rect.centerx+5, self.rect.top, 20, 40, 10))
            jumlah_peluru -= 2
        else:
            grup_peluru.add(Bullet("peluru2.png", self.rect.centerx-10, self.rect.top, 20, 40, 10))
            jumlah_peluru -= 1
        suara_dor.play()

# Kelas musuh dan boss tetap sama seperti sebelumnya...

# Fungsi spawn musuh tetap sama seperti sebelumnya...

# Inisialisasi pemain
PEMAIN1 = Player("pesawat2.png", 0, 0, 100, 100, 5)
PEMAIN1.rect.centerx = SCREEN_WIDTH // 2
PEMAIN1.rect.bottom = SCREEN_HEIGHT - 20

# Spawn halangan
grup_halangan.add(Halangan(200, 300), Halangan(400, 300))

# === LOOP UTAMA ===
while GAME_ON:
    FPS.tick(60)
    SCREEN.blit(background, (0, 0))

    # Spawn musuh batch 3 jika tidak ada boss aktif
    if not boss_active:
        spawn_timer += 1
        if spawn_timer >= spawn_interval and len(grup_musuh) <= max_musuh_aktif - 3:
            for _ in range(3):
                grup_musuh.add(spawn_enemy())
            spawn_timer = 0

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            GAME_ON = False
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                tembak = True
            if event.key == pygame.K_e and game_over:
                reset_game()

    if game_over:
        text_game_over = "GAME OVER - Tekan E untuk Respawn"
        text_width = FONT1.size(text_game_over)[0]
        render_text_outline(text_game_over, FONT1, (255,0,0), (0,0,0), (SCREEN_WIDTH - text_width)//2, SCREEN_HEIGHT//2)
        pygame.display.update()
        continue

    # Update pemain
    PEMAIN1.update()
    PEMAIN1.draw()

    # Tembakan
    if tembak and cooldown == 0:
        PEMAIN1.tembak()
        cooldown = 20
    elif cooldown > 0:
        cooldown -= 1
    tembak = False

    # Update semua sprite
    grup_peluru.update()
    grup_peluru.draw(SCREEN)
    grup_musuh.update()
    grup_musuh.draw(SCREEN)
    grup_powerup.update()
    grup_powerup.draw(SCREEN)
    grup_reload.update()
    grup_reload.draw(SCREEN)
    grup_halangan.draw(SCREEN)

    if boss_active and boss:
        boss.update()
        boss.draw()
        grup_peluru_boss.update()
        grup_peluru_boss.draw(SCREEN)

    # Power-up timer
    if powerup_aktif:
        powerup_timer -= 1
        if powerup_timer <= 0:
            powerup_aktif = False

    # Tabrakan peluru vs musuh
    for peluru in grup_peluru:
        musuh_kena = pygame.sprite.spritecollide(peluru, grup_musuh, False)
        for m in musuh_kena:
            peluru.kill()
            if hasattr(m, "hit"): m.hit()
            else: m.kill()
            nilai += 1
            total_kill += 1

    # Tabrakan peluru vs boss
    if boss_active and boss:
        if pygame.sprite.spritecollide(boss, grup_peluru, True):
            boss.hit()
            nilai += 5

    # Tabrakan peluru boss vs pemain
    if pygame.sprite.spritecollide(PEMAIN1, grup_peluru_boss, True) and damage_cooldown == 0:
        darah_pemain -= 10
        damage_cooldown = 30

    # Tabrakan musuh vs pemain
    if pygame.sprite.spritecollide(PEMAIN1, grup_musuh, False) and damage_cooldown == 0:
        darah_pemain -= 1
        damage_cooldown = 30

    # Tabrakan power-up biasa
    if pygame.sprite.spritecollide(PEMAIN1, grup_powerup, True):
        aktifkan_powerup()

    # Tabrakan power-up reload
    if pygame.sprite.spritecollide(PEMAIN1, grup_reload, True):
        jumlah_peluru += 20

    # Tabrakan pemain vs halangan
    if pygame.sprite.spritecollide(PEMAIN1, grup_halangan, False) and damage_cooldown == 0:
        darah_pemain -= 5
        damage_cooldown = 30

    # Update level berdasarkan total kill
    level = total_kill // 6 + 1

    # Spawn boss tiap 10 level mulai dari level 10
    if level >= 10 and level % 10 == 0 and not boss_active and not boss_killed:
        boss_type = random.choice(["boss1", "boss2"])
        if boss_type == "boss1":
            boss = Boss(SCREEN_WIDTH // 2 - 100, -200)
        else:
            boss = Boss2(SCREEN_WIDTH // 2 - 100, -200)
        boss_active = True
        grup_musuh.empty()

    # Spawn power-up biasa
    if random.randint(1, 300) == 1:
        x = random.randint(50, SCREEN_WIDTH - 50)
        grup_powerup.add(PowerUp(x, -50))

    # Spawn power-up reload
    if random.randint(1, 500) == 1:
        x = random.randint(50, SCREEN_WIDTH - 50)
        grup_reload.add(PowerUpReload(x, -50))

    # Render UI
    render_text_outline(f"Skor: {nilai}", FONT1, (255,255,255), (0,0,0), 10, 10)
    render_text_outline(f"Level: {level}", FONT1, (255,255,255), (0,0,0), 10, 50)
    render_text_outline(f"Nyawa: {darah_pemain}", FONT1, (255,0,0), (0,0,0), 10, 90)
    render_text_outline(f"Lolos: {lewat}", FONT1, (255,255,0), (0,0,0), 10, 130)
    render_text_outline(f"Peluru: {jumlah_peluru}", FONT1, (0,255,255), (0,0,0), 10, 170)

    # Game over jika darah habis
    if darah_pemain <= 0:
        game_over = True

    # Cooldown damage
    if damage_cooldown > 0:
        damage_cooldown -= 1

    pygame.display.update()

# Keluar dari game
pygame.quit()

