import tkinter as tk
import math
import time
import random

WIDTH, HEIGHT = 1400, 1000
CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2

SAT_SIZE = 100
VISUAL_RADIUS = 34

wobble_amplitude_x = 10
wobble_amplitude_y = 8
wobble_freq_x = 0.035
wobble_freq_y = 0.042

# LIDAR SETTINGS
LIDAR_RADIUS = 180
LIDAR_DOT_SIZE = 4
LIDAR_RING_COUNT = 14
LIDAR_DOTS_PER_RING = 36

LIDAR_DETECT_RANGE = 250
LIDAR_MORPH_DOT_SIZE = 9
LIDAR_MORPH_DOT_COLOR = "#ffff00"
LIDAR_MORPH_SCATTER = 10
LIDAR_MORPH_ANGLE_TOLERANCE = 0.5

LASER_BEAM_DURATION = 0.5
LASER_BEAM_WIDTH = 5
LASER_BEAM_COLOR = "#ff4444"
LASER_REDIRECT_FORCE = 4.0

# Slow asteroids
ASTEROID_SPEED_MIN = 0.08
ASTEROID_SPEED_MAX = 0.20

CENTER_PULL_STRENGTH = 0.015
MAX_DISTANCE_FROM_CENTER = 350

NUM_ASTEROIDS = 4
MIN_RADIUS = 18
MAX_RADIUS = 55

ASTEROID_COLORS = [
    "#ea0a0a", "#33ff33", "#4646f8", "#33ffff", "#9933ff",
    "#ff33ff",
]

root = tk.Tk()
root.title("Satellite vs 4 Asteroids - Shoot on Outermost Ring")

canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black")
canvas.pack()

def create_stars(num=900):
    for _ in range(num):
        x = random.randint(0, WIDTH)
        y = random.randint(0, HEIGHT)
        size = random.randint(1, 4)
        canvas.create_oval(x, y, x + size, y + size, fill="white", tags="stars")

create_stars()

start_time = time.time()
simulation_running = True

satellite_pos = [CENTER_X, CENTER_Y]
satellite_vel = [0.0, 0.0]

wander_angle = random.uniform(0, math.tau)
wander_change_speed = 0.009
wander_base_speed = 0.7

laser_beams = [] 
satellite_parts = []

def create_satellite():
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#86868a", outline="#a0a0a8", width=3))
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#888888", outline="#bbbbbb", width=1))
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#666666", outline="#999999", width=1))
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#777777", outline="#aaaaaa", width=1))
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#777777", outline="#aaaaaa", width=1))
    satellite_parts.append(canvas.create_polygon(0,0,0,0,0,0,0,0, fill="#5a7899", outline="#a0c0d8", width=2))
    satellite_parts.append(canvas.create_polygon(0,0,0,0,0,0,0,0, fill="#3a5879", outline=""))
    satellite_parts.append(canvas.create_polygon(0,0,0,0,0,0,0,0, fill="#6a8aaa", outline="#98b0d0", width=2))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#6a8aaa", outline="#98b0d0", width=2))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#6a8aaa", outline="#98b0d0", width=2))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#1a1a33", outline="#404060", width=1))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#666666", outline="#999999", width=4))
    satellite_parts.append(canvas.create_rectangle(0,0,0,0, fill="#4a6078", outline="#8ca0c0", width=1.5))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#111122", outline="#88aaff", width=1))
    satellite_parts.append(canvas.create_oval(0,0,0,0, fill="#6a8aaa", outline="#98b0d0", width=3))  # central dome

create_satellite()

def update_satellite_visual(px, py, sim_time):
    global laser_beams

    sat_size = SAT_SIZE
    canvas.delete("lidar_dot")

    lidar_x = px
    lidar_y = py - sat_size//2 - 18

    closest_ast = None
    closest_dist = float('inf')

    for ast in asteroids:
        dist = math.hypot(ast.x - lidar_x, ast.y - lidar_y)
        if dist < closest_dist:
            closest_dist = dist
            closest_ast = ast

    is_morphing = closest_dist < LIDAR_DETECT_RANGE

    # Draw LIDAR rings
    for ring in range(1, LIDAR_RING_COUNT + 1):
        ring_radius = LIDAR_RADIUS * (ring / LIDAR_RING_COUNT)
        dots_in_ring = int(LIDAR_DOTS_PER_RING * (ring / LIDAR_RING_COUNT)) + 6
        angle_step = 2 * math.pi / dots_in_ring

        for i in range(dots_in_ring):
            dot_angle = i * angle_step
            dot_x = lidar_x + math.cos(dot_angle) * ring_radius
            dot_y = lidar_y + math.sin(dot_angle) * ring_radius

            canvas.create_oval(
                dot_x - LIDAR_DOT_SIZE//2, dot_y - LIDAR_DOT_SIZE//2,
                dot_x + LIDAR_DOT_SIZE//2, dot_y + LIDAR_DOT_SIZE//2,
                fill="#00ff88", outline="", tags="lidar_dot"
            )

    # Fixed body parts
    canvas.coords(satellite_parts[0], px - sat_size//2, py - sat_size//2, px + sat_size//2, py + sat_size//2)
    
    post_x = px + 20
    post_y = py - sat_size//2 - 7
    canvas.coords(satellite_parts[1], post_x - 3.5, post_y - 7, post_x + 3.5, post_y + 7)
    cross_y = post_y - 7 - 4
    canvas.coords(satellite_parts[2], post_x - 17, cross_y - 4, post_x + 17, cross_y + 4)
    mini_y = cross_y - 7
    canvas.coords(satellite_parts[3], post_x - 14, mini_y - 5, post_x - 8, mini_y + 5)
    canvas.coords(satellite_parts[4], post_x + 8, mini_y - 5, post_x + 14, mini_y + 5)

    canvas.coords(satellite_parts[14], px - 42, py - 42, px + 42, py + 42)

    # Turret rotation
    pivot_x = post_x + 11 + 19
    pivot_y = mini_y - 5

    if closest_ast and is_morphing:
        target_angle = math.atan2(closest_ast.y - pivot_y, closest_ast.x - pivot_x)
    else:
        target_angle = 0

    cos_a = math.cos(target_angle)
    sin_a = math.sin(target_angle)

    # Rotating housing
    hw, hh = 19, 12
    housing_points = [-hw,-hh, hw,-hh, hw,hh, -hw,hh]
    rotated_h = []
    for i in range(0, 8, 2):
        x = housing_points[i]
        y = housing_points[i+1]
        rx = x * cos_a - y * sin_a
        ry = x * sin_a + y * cos_a
        rotated_h.extend([pivot_x + rx, pivot_y + ry])
    canvas.coords(satellite_parts[5], *rotated_h)

    # Inner housing
    hw_i, hh_i = 15, 8
    inner_points = [-hw_i,-hh_i, hw_i,-hh_i, hw_i,hh_i, -hw_i,hh_i]
    rotated_i = []
    for i in range(0, 8, 2):
        x = inner_points[i]
        y = inner_points[i+1]
        rx = x * cos_a - y * sin_a
        ry = x * sin_a + y * cos_a
        rotated_i.extend([pivot_x + rx, pivot_y + ry])
    canvas.coords(satellite_parts[6], *rotated_i)

    # Rotating barrel
    barrel_length = 60
    barrel_half_width = 10

    tip_x = pivot_x + cos_a * barrel_length
    tip_y = pivot_y + sin_a * barrel_length

    bx1 = pivot_x + (-sin_a) * barrel_half_width
    by1 = pivot_y + cos_a   * barrel_half_width
    bx2 = pivot_x + sin_a   * barrel_half_width
    by2 = pivot_y + (-cos_a) * barrel_half_width
    tx1 = tip_x   + (-sin_a) * barrel_half_width
    ty1 = tip_y   + cos_a   * barrel_half_width
    tx2 = tip_x   + sin_a   * barrel_half_width
    ty2 = tip_y   + (-cos_a) * barrel_half_width

    canvas.coords(satellite_parts[7], bx1,by1, bx2,by2, tx2,ty2, tx1,ty1)

    # Muzzle
    canvas.coords(satellite_parts[8], tip_x-10, tip_y-10, tip_x+10, tip_y+10)
    canvas.coords(satellite_parts[9], tip_x-6, tip_y-6, tip_x+6, tip_y+6)
    canvas.coords(satellite_parts[10], tip_x-4, tip_y-4, tip_x+4, tip_y+4)

    barrel_tip_x = tip_x
    barrel_tip_y = tip_y

    # ─── SHOOT WHEN ASTEROID HITS THE OUTERMOST RING ─────────────────
    outermost_ring_radius = LIDAR_RADIUS * (13 / LIDAR_RING_COUNT)   # almost the full radius

    if (closest_ast and is_morphing and 
        closest_dist >= outermost_ring_radius):     # ← Hits the outer ring

        if not any(b[2] == closest_ast for b in laser_beams):
            beam = canvas.create_line(
                barrel_tip_x, barrel_tip_y,
                closest_ast.x, closest_ast.y,
                fill=LASER_BEAM_COLOR, width=LASER_BEAM_WIDTH, tags="laser_beam"
            )
            laser_beams.append((beam, sim_time, closest_ast))

            dx = closest_ast.x - px
            dy = closest_ast.y - py
            dist = math.hypot(dx, dy) or 1
            push_x = (dx / dist) * LASER_REDIRECT_FORCE
            push_y = (dy / dist) * LASER_REDIRECT_FORCE
            
            closest_ast.vx += push_x
            closest_ast.vy += push_y
            closest_ast.vx *= 0.40   # slow down after hit
            closest_ast.vy *= 0.40

    # Update laser beams
    new_beams = []
    for beam, t, ast in laser_beams:
        if sim_time - t < LASER_BEAM_DURATION:
            canvas.coords(beam, barrel_tip_x, barrel_tip_y, ast.x, ast.y)
            new_beams.append((beam, t, ast))
        else:
            canvas.delete(beam)
    laser_beams = new_beams

    # Fixed lidar parts
    canvas.coords(satellite_parts[12], lidar_x - 14, lidar_y - 9, lidar_x + 14, lidar_y + 9)
    canvas.coords(satellite_parts[13], lidar_x - 5, lidar_y - 5, lidar_x + 5, lidar_y + 5)

    # Wobble
    if simulation_running:
        wx = wobble_amplitude_x * math.sin(wobble_freq_x * sim_time * 2 * math.pi)
        wy = wobble_amplitude_y * math.sin(wobble_freq_y * sim_time * 2 * math.pi)
    else:
        wx = wy = 0

    for item in satellite_parts:
        canvas.tag_raise(item)
        canvas.move(item, wx, wy)
    for item in satellite_parts:
        canvas.move(item, -wx, -wy)

    canvas.tag_raise("laser_beam")
    canvas.tag_raise("stars")

class Asteroid:
    def __init__(self, x, y, r, color):
        self.x = x
        self.y = y
        self.r = r
        self.color = color
        self.vx = random.uniform(-ASTEROID_SPEED_MAX, ASTEROID_SPEED_MAX)
        self.vy = random.uniform(-ASTEROID_SPEED_MAX, ASTEROID_SPEED_MAX)
        self.item = canvas.create_oval(x-r, y-r, x+r, y+r,
                                       fill=color, outline="#222222", width=2)

    def update(self):
        if not simulation_running:
            return
        self.x += self.vx
        self.y += self.vy

        # Wrap around (no bounce)
        if self.x < -self.r:
            self.x = WIDTH + self.r
        elif self.x > WIDTH + self.r:
            self.x = -self.r

        if self.y < -self.r:
            self.y = HEIGHT + self.r
        elif self.y > HEIGHT + self.r:
            self.y = -self.r

        canvas.coords(self.item, self.x-self.r, self.y-self.r, self.x+self.r, self.y+self.r)

    def distance_to(self, ox, oy):
        return math.hypot(self.x - ox, self.y - oy)

asteroids = []
for i in range(NUM_ASTEROIDS):
    angle = i * (2 * math.pi / NUM_ASTEROIDS)
    dist = random.uniform(180, 420)
    x = CENTER_X + math.cos(angle) * dist
    y = CENTER_Y + math.sin(angle) * dist
    r = random.uniform(MIN_RADIUS, MAX_RADIUS)
    color = ASTEROID_COLORS[i % len(ASTEROID_COLORS)]
    asteroids.append(Asteroid(x, y, r, color))

def update():
    global simulation_running, wander_angle, wander_base_speed

    sim_time = time.time() - start_time

    if simulation_running:
        wander_angle += random.uniform(-wander_change_speed, wander_change_speed)
        wander_base_speed += random.uniform(-0.02, 0.02)
        wander_base_speed = max(0.5, min(1.8, wander_base_speed))

        satellite_vel[0] = math.cos(wander_angle) * wander_base_speed
        satellite_vel[1] = math.sin(wander_angle) * wander_base_speed

        dx = CENTER_X - satellite_pos[0]
        dy = CENTER_Y - satellite_pos[1]
        dist = math.hypot(dx, dy)

        if dist > 80:
            pull_factor = min(1.0, (dist / MAX_DISTANCE_FROM_CENTER) ** 1.5)
            pull_x = dx * CENTER_PULL_STRENGTH * pull_factor
            pull_y = dy * CENTER_PULL_STRENGTH * pull_factor
            satellite_vel[0] += pull_x
            satellite_vel[1] += pull_y

        satellite_pos[0] += satellite_vel[0]
        satellite_pos[1] += satellite_vel[1]

        update_satellite_visual(satellite_pos[0], satellite_pos[1], sim_time)

        for ast in asteroids:
            ast.update()

            if ast.distance_to(satellite_pos[0], satellite_pos[1]) < ast.r + (SAT_SIZE//2 + 15):
                simulation_running = False
                satellite_vel[0] = satellite_vel[1] = 0

    root.after(16, update)

update()
root.mainloop()