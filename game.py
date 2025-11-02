from ursina import *
from ursina.prefabs.first_person_controller import FirstPersonController
from PIL import Image
import random
import math
import os
from ursina import application

app = Ursina()

window.color = color.rgb(255, 150, 200)

scene.fog_color = color.rgb(255, 150, 200)
scene.fog_density = 0.04

game_timer = 0
flicker_timer = 0
sound_timer = 0
shake_timer = 0
entity_timer = 0
footstep_timer = 0
shadow_timer = 0
text_timer = 0
fog_timer = 0
color_timer = 0
hallucination_timer = 0
creepy_entities = []
shadows = []
texts = []
hallucinations = []


window.fps_counter.enabled = False
window.borderless = True
camera.fov = 100
camera.clip_plane_near = 0.1
camera.clip_plane_far = 100


render_texture = Texture(Image.new('RGBA', (320, 180)))
camera.render_texture = render_texture
camera.render_target = render_texture
camera.render_mode = '2d'


fullscreen_quad = Entity(
    parent=camera.ui,
    model='quad',
    texture=render_texture,
    scale=(2, 2),
    z=-1,
    collider=None
)

checker_texture = load_texture('white_cube')
checker_texture.filtering = False 


for x in range(-10, 11):
    for z in range(-10, 11):
        color_tile = color.white if (x + z) % 2 == 0 else color.black
        tile = Entity(
            model='cube',
            texture=checker_texture,
            color=color_tile,
            scale=(1, 0.1, 1),
            position=(x, 0, z)
        )

class CustomFirstPersonController(FirstPersonController):
    def __init__(self):
        super().__init__()
        self.walk_speed = 5
        self.run_speed = 10
        self.current_speed = self.walk_speed
        self.is_sprinting = False
        self.gravity = 0.5
        self.jump_height = 0.7
        
        self.max_stamina = 100
        self.stamina = self.max_stamina
        self.stamina_regen = 20
        self.sprint_drain = 30
        self.can_sprint = True

    def update(self):
        if self.is_sprinting and self.stamina > 0 and self.can_sprint:
            self.speed = self.run_speed
            self.stamina = max(0, self.stamina - self.sprint_drain * time.dt)
            
            if self.stamina <= 0:
                self.is_sprinting = False
                self.can_sprint = False
        else:
            self.speed = self.walk_speed
            if not self.is_sprinting:
                self.stamina = min(self.max_stamina, self.stamina + self.stamina_regen * time.dt)
                if self.stamina > self.max_stamina * 0.2:
                    self.can_sprint = True
        
        super().update()

player = CustomFirstPersonController()

def input(key):
    if key == 'left shift up' or key == 'right shift up':
        if player.can_sprint and player.stamina > 0:
            player.is_sprinting = not player.is_sprinting
    if key == 'escape':
        application.quit()

tile_size = 1
render_distance = 6 

tiles = {}

def create_tile(x, z):
    key = (x, z)
    if key not in tiles:
        
        tile_color = color.black if (x + z) % 2 == 0 else color.white
        tile = Entity(
            model='plane',
            scale=(tile_size, 100, tile_size),
            position=(x * tile_size, 0, z * tile_size),
            color=tile_color,
            collider='box'
        )
        tiles[key] = tile




repeat = 5000


ground = Entity(
    model='plane',
    scale=(tile_size * repeat, 1, tile_size * repeat),
    texture='white_cube',           
    texture_scale=(repeat, repeat),
    collider='box'
)



class Nextbot(Entity):
    def __init__(self, texture_name, position):
        script_dir = os.path.dirname(os.path.abspath(__file__))
        image_path = os.path.join(script_dir, texture_name)

        if not os.path.exists(image_path):
            print(f"Warning: Image not found at {image_path}")
            scaled_width = 1
            target_height = 2
        else:
            img = Image.open(image_path)
            width, height = img.size
            target_height = 2
            aspect_ratio = width / height
            scaled_width = target_height * aspect_ratio

        super().__init__(
            model='quad',
            texture=texture_name,
            scale=(scaled_width, target_height),
            position=position,
            billboard=True,
            collider='box'
        )
        self.speed = 3
        self.health = 100

    def update(self):
        if player.enabled and distance(self.position, player.position) > 1:
            dir_to_player = (player.position - self.position).normalized()
            self.position += dir_to_player * self.speed * time.dt

            self.y = 1

            if distance(self.position, player.position) < 1.5:
                print("Hit by nextbot!")

def generate_random_structure(num_structures=10):
    for _ in range(num_structures):
        x = random.randint(-20, 20)
        z = random.randint(-20, 20)
        y = random.uniform(0.5, 5)
        scale = random.uniform(0.5, 2)
        Entity(model='cube', position=(x, y, z), scale=scale, color=color.black)

nextbots = []
spawn_timer = 0
SPAWN_INTERVAL = 5
MAX_NEXTBOTS = 5

def update():
    global game_timer, flicker_timer, sound_timer, shake_timer, entity_timer, footstep_timer, shadow_timer, text_timer, fog_timer, color_timer, hallucination_timer, spawn_timer, MAX_NEXTBOTS, SPAWN_INTERVAL
    game_timer += time.dt
    if game_timer > 20:
        SPAWN_INTERVAL = 2
        MAX_NEXTBOTS = 10
    cam_x = int(camera.x // tile_size)
    cam_z = int(camera.z // tile_size)
    for dx in range(-render_distance, render_distance + 1):
        for dz in range(-render_distance, render_distance + 1):
            create_tile(cam_x + dx, cam_z + dz)
    ground.x = round(camera.x / tile_size) * tile_size
    ground.z = round(camera.z / tile_size) * tile_size
    if game_timer > 20:
        flicker_timer += time.dt
        if flicker_timer > random.uniform(1, 3):
            flicker_timer = 0
            if tiles:
                key = random.choice(list(tiles.keys()))
                original_color = tiles[key].color
                tiles[key].color = color.red if original_color == color.white else color.white
                invoke(lambda: setattr(tiles[key], 'color', original_color), delay=0.1)
        sound_timer += time.dt
        if sound_timer > random.uniform(5, 10):
            sound_timer = 0
            Audio('whisper.wav', autoplay=True)
        shake_timer += time.dt
        if shake_timer > random.uniform(10, 20):
            shake_timer = 0
            camera.x += random.uniform(-0.05, 0.05)
            camera.y += random.uniform(-0.05, 0.05)
            invoke(lambda: setattr(camera, 'x', camera.x - random.uniform(-0.05, 0.05)), delay=0.5)
            invoke(lambda: setattr(camera, 'y', camera.y - random.uniform(-0.05, 0.05)), delay=0.5)
        entity_timer += time.dt
        if entity_timer > random.uniform(7, 15):
            entity_timer = 0
            ent = Entity(model='cube', position=(player.x + random.uniform(-10,10), random.uniform(1,3), player.z + random.uniform(-10,10)), scale=0.5, color=color.gray)
            creepy_entities.append(ent)
            invoke(lambda: destroy(ent), delay=3)
        if player.speed > 0.1:
            footstep_timer += time.dt
            if footstep_timer > 0.5:
                footstep_timer = 0
                Audio('footstep.wav', autoplay=True)
        shadow_timer += time.dt
        if shadow_timer > random.uniform(8, 12):
            shadow_timer = 0
            shad = Entity(model='quad', position=(player.x + random.uniform(-5,5), 0.1, player.z + random.uniform(-5,5)), scale=(2,2), color=color.black, rotation=(90,0,0))
            shadows.append(shad)
            def move_shadow():
                shad.x += random.uniform(-0.1,0.1)
                shad.z += random.uniform(-0.1,0.1)
            shad.update = move_shadow
            invoke(lambda: destroy(shad), delay=5)
        text_timer += time.dt
        if text_timer > random.uniform(12, 18):
            text_timer = 0
            txt = Text(text=random.choice(['You are not alone', 'They are watching', 'Run']), position=(random.uniform(-0.5,0.5), random.uniform(-0.5,0.5)), scale=2, color=color.red)
            texts.append(txt)
            invoke(lambda: destroy(txt), delay=2)
        fog_timer += time.dt
        if fog_timer > random.uniform(6, 10):
            fog_timer = 0
            scene.fog_density = random.uniform(0.02, 0.08)
        color_timer += time.dt
        if color_timer > random.uniform(15, 25):
            color_timer = 0
            window.color = color.rgb(random.randint(200,255), random.randint(100,200), random.randint(150,250))
            invoke(lambda: setattr(window, 'color', color.rgb(255,150,200)), delay=1)
        hallucination_timer += time.dt
        if hallucination_timer > random.uniform(20, 30):
            hallucination_timer = 0
            hall = Nextbot("nextbot.png", Vec3(player.x + random.uniform(-10,10), 1, player.z + random.uniform(-10,10)))
            hallucinations.append(hall)
            invoke(lambda: destroy(hall), delay=5)
    if game_timer > 20:
        spawn_timer -= time.dt
        if spawn_timer <= 0 and len(nextbots) < MAX_NEXTBOTS:
            spawn_distance = random.uniform(15, 25)
            spawn_angle = random.uniform(0, math.pi * 2)
            spawn_x = player.x + math.cos(spawn_angle) * spawn_distance
            spawn_z = player.z + math.sin(spawn_angle) * spawn_distance
            new_nextbot = Nextbot("nextbot.png", Vec3(spawn_x, 1, spawn_z))
            nextbots.append(new_nextbot)
            spawn_timer = SPAWN_INTERVAL
    nextbots[:] = [bot for bot in nextbots if bot.enabled]
    creepy_entities[:] = [e for e in creepy_entities if e.enabled]
    shadows[:] = [s for s in shadows if s.enabled]
    texts[:] = [t for t in texts if t.enabled]
    hallucinations[:] = [h for h in hallucinations if h.enabled]

generate_random_structure(15)

app.run()
