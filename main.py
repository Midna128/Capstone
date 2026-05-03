import tkinter as tk
import math
import time
import random
 
# ────────────── SETTINGS ──────────────
WIDTH, HEIGHT = 1400, 1000
CENTER_X, CENTER_Y = WIDTH // 2, HEIGHT // 2
 
SAT_SIZE = 100
 
wobble_amplitude_x = 10
wobble_amplitude_y = 8
wobble_freq_x = 0.035
wobble_freq_y = 0.042
 
# LIDAR SETTINGS
LIDAR_RADIUS = 180
LIDAR_DOT_SIZE = 4.5
LIDAR_RING_COUNT = 18
LIDAR_DOTS_PER_RING = 36
 
LIDAR_DETECT_RANGE = 250
 
LASER_BEAM_DURATION = 0.5
LASER_BEAM_WIDTH = 5
LASER_BEAM_COLOR = "#ff4444"
LASER_REDIRECT_FORCE = 4.0
 
CENTER_PULL_STRENGTH = 0.015
MAX_DISTANCE_FROM_CENTER = 350
 
NUM_DEBRIS = 4
MIN_SIZE = 22
MAX_SIZE = 58
 
# ── Debris-to-debris collision settings ──
DEBRIS_COLLISION_RESTITUTION = 0.92   # 1.0 = perfectly elastic; <1 loses a bit of energy
DEBRIS_COLLISION_RADIUS_FACTOR = 0.85 # treat each chunk's effective radius as size * this
 
# Rotation smoothing
current_angle = 0.0
ROTATION_SMOOTHING = 0.12
 
root = tk.Tk()
root.title("Satellite vs Space Debris - 16 LIDAR Rings")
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
 
# ────────────── SPACE DEBRIS CLASS ──────────────
class SpaceDebris:
    def __init__(self, x, y, size):
        self.x = x
        self.y = y
        self.size = size
        # Use size as a stand-in for mass (area ~ size^2 works nicely)
        self.mass = size * size
        self.angle = random.uniform(0, math.tau)
        self.rotation_speed = random.uniform(-0.04, 0.04)
 
        self.color = random.choice([
            "#aaaaaa", "#888888", "#bbbbbb", "#999999",
            "#cccccc", "#777777", "#a0a0a0"
        ])
 
        self.points = self.generate_jagged_shape(size)
 
        self.item = canvas.create_polygon(
            self.get_current_coords(),
            fill=self.color,
            outline="#555555",
            width=2
        )
 
    def generate_jagged_shape(self, base_size):
        num_points = random.randint(8, 14)
        points = []
        for i in range(num_points):
            angle = i * (2 * math.pi / num_points)
            radius = base_size * random.uniform(0.65, 1.35)
            px = math.cos(angle) * radius
            py = math.sin(angle) * radius
            points.extend([px, py])
        return points
 
    def get_current_coords(self):
        rotated = []
        cos_r = math.cos(self.angle)
        sin_r = math.sin(self.angle)
        for i in range(0, len(self.points), 2):
            px = self.points[i]
            py = self.points[i + 1]
            rx = px * cos_r - py * sin_r
            ry = px * sin_r + py * cos_r
            rotated.extend([self.x + rx, self.y + ry])
        return rotated
 
    def update(self):
        if not simulation_running:
            return
        self.x += self.vx
        self.y += self.vy
        self.angle += self.rotation_speed
 
        if self.x < -self.size * 1.5: self.x = WIDTH + self.size * 1.5
        if self.x > WIDTH + self.size * 1.5: self.x = -self.size * 1.5
        if self.y < -self.size * 1.5: self.y = HEIGHT + self.size * 1.5
        if self.y > HEIGHT + self.size * 1.5: self.y = -self.size * 1.5
 
        canvas.coords(self.item, *self.get_current_coords())
 
    def distance_to(self, ox, oy):
        return math.hypot(self.x - ox, self.y - oy)
 
 
# ────────────── DEBRIS-TO-DEBRIS COLLISIONS ──────────────
def check_debris_collisions():
    """
    Pairwise collision check. On overlap:
      1. Push the two pieces apart so they don't stick.
      2. Apply an elastic collision impulse along the contact normal
         (1D elastic collision, mass-weighted), preserving the tangential
         component of velocity.
      3. Add a little spin kick for visual flair.
    Never disables simulation_running — purely redirects.
    """
    n = len(debris_list)
    for i in range(n):
        a = debris_list[i]
        for j in range(i + 1, n):
            b = debris_list[j]
 
            dx = b.x - a.x
            dy = b.y - a.y
            dist = math.hypot(dx, dy)
            min_dist = (a.size + b.size) * DEBRIS_COLLISION_RADIUS_FACTOR
 
            if dist == 0:
                # Exactly overlapping — nudge apart on a random axis to avoid NaN
                dx, dy = random.uniform(-1, 1), random.uniform(-1, 1)
                dist = math.hypot(dx, dy) or 1.0
 
            if dist < min_dist:
                # Unit normal from a -> b
                nx = dx / dist
                ny = dy / dist
 
                # 1) Positional correction so they no longer overlap.
                # Split the overlap by inverse mass so the lighter chunk moves more.
                overlap = min_dist - dist
                inv_ma = 1.0 / a.mass
                inv_mb = 1.0 / b.mass
                inv_sum = inv_ma + inv_mb
                a.x -= nx * overlap * (inv_ma / inv_sum)
                a.y -= ny * overlap * (inv_ma / inv_sum)
                b.x += nx * overlap * (inv_mb / inv_sum)
                b.y += ny * overlap * (inv_mb / inv_sum)
 
                # 2) Velocity along the normal
                rvx = b.vx - a.vx
                rvy = b.vy - a.vy
                vel_along_normal = rvx * nx + rvy * ny
 
                # Already separating — no impulse needed
                if vel_along_normal > 0:
                    continue
 
                e = DEBRIS_COLLISION_RESTITUTION
                impulse = -(1 + e) * vel_along_normal / inv_sum
                ix = impulse * nx
                iy = impulse * ny
 
                a.vx -= ix * inv_ma
                a.vy -= iy * inv_ma
                b.vx += ix * inv_mb
                b.vy += iy * inv_mb
 
                # 3) Visual spin kick proportional to impact strength
                impact = abs(vel_along_normal)
                spin = min(0.05, impact * 0.01)
                a.rotation_speed += random.choice((-1, 1)) * spin
                b.rotation_speed += random.choice((-1, 1)) * spin
                # Clamp spin so things don't become strobe lights
                a.rotation_speed = max(-0.12, min(0.12, a.rotation_speed))
                b.rotation_speed = max(-0.12, min(0.12, b.rotation_speed))
 
 
# Create space debris
debris_list = []
for i in range(NUM_DEBRIS):
    angle = i * (2 * math.pi / NUM_DEBRIS)
    dist = random.uniform(180, 420)
    x = CENTER_X + math.cos(angle) * dist
    y = CENTER_Y + math.sin(angle) * dist
    size = random.uniform(MIN_SIZE, MAX_SIZE)
 
    debris = SpaceDebris(x, y, size)
    debris.vx = random.uniform(-0.18, 0.18)
    debris.vy = random.uniform(-0.18, 0.18)
    debris_list.append(debris)
 
# ────────────── UPDATE ──────────────
def update_satellite_visual(px, py, sim_time):
    global laser_beams, current_angle
 
    sat_size = SAT_SIZE
    canvas.delete("lidar_dot")
 
    # Actual LIDAR sensor position (for targeting & distance) - UNCHANGED
    lidar_x = px
    lidar_y = py - sat_size//2 - 18
 
    # Find closest debris
    closest_debris = None
    closest_dist = float('inf')
    for deb in debris_list:
        dist = math.hypot(deb.x - lidar_x, deb.y - lidar_y)
        if dist < closest_dist:
            closest_dist = dist
            closest_debris = deb
 
    is_morphing = closest_dist < LIDAR_DETECT_RANGE
 
    # Draw LIDAR rings - Dots shifted slightly down for better visual centering
    dot_offset_y = 12
 
    for ring in range(1, LIDAR_RING_COUNT + 1):
        ring_radius = LIDAR_RADIUS * (ring / LIDAR_RING_COUNT)
        dots_in_ring = int(LIDAR_DOTS_PER_RING * (ring / LIDAR_RING_COUNT)) + 6
        angle_step = 2 * math.pi / dots_in_ring
        for i in range(dots_in_ring):
            dot_angle = i * angle_step
            dot_x = lidar_x + math.cos(dot_angle) * ring_radius
            dot_y = lidar_y + math.sin(dot_angle) * ring_radius + dot_offset_y
            canvas.create_oval(
                dot_x - LIDAR_DOT_SIZE//2, dot_y - LIDAR_DOT_SIZE//2,
                dot_x + LIDAR_DOT_SIZE//2, dot_y + LIDAR_DOT_SIZE//2,
                fill="#00ff88", outline="", tags="lidar_dot"
            )
 
    # Fixed satellite body parts
    canvas.coords(satellite_parts[0], px - sat_size//2, py - sat_size//2, px + sat_size//2, py + sat_size//2)
    post_x = px + 20
    post_y = py - sat_size//2 - 7
    canvas.coords(satellite_parts[1], post_x - 3.5, post_y - 7, post_x + 3.5, post_y + 7)
    cross_y = post_y - 7 - 4
    mini_y = cross_y - 7
    canvas.coords(satellite_parts[2], post_x - 17, cross_y - 4, post_x + 17, cross_y + 4)
    canvas.coords(satellite_parts[3], post_x - 14, mini_y - 5, post_x - 8, mini_y + 5)
    canvas.coords(satellite_parts[4], post_x + 8, mini_y - 5, post_x + 14, mini_y + 5)
    canvas.coords(satellite_parts[14], px - 42, py - 42, px + 42, py + 42)
 
    # Smooth turret rotation
    pivot_x = post_x + 11 + 19
    pivot_y = mini_y - 5
    if closest_debris and is_morphing:
        target_angle = math.atan2(closest_debris.y - pivot_y, closest_debris.x - pivot_x)
        diff = (target_angle - current_angle + math.pi) % (2 * math.pi) - math.pi
        current_angle += diff * ROTATION_SMOOTHING
 
    cos_a = math.cos(current_angle)
    sin_a = math.sin(current_angle)
 
    # Rotating housing
    hw, hh = 19, 12
    housing_points = [-hw,-hh, hw,-hh, hw,hh, -hw,hh]
    rotated_h = []
    for i in range(0, 8, 2):
        x = housing_points[i]; y = housing_points[i+1]
        rx = x * cos_a - y * sin_a
        ry = x * sin_a + y * cos_a
        rotated_h.extend([pivot_x + rx, pivot_y + ry])
    canvas.coords(satellite_parts[5], *rotated_h)
 
    # Inner housing
    hw_i, hh_i = 15, 8
    inner_points = [-hw_i,-hh_i, hw_i,-hh_i, hw_i,hh_i, -hw_i,hh_i]
    rotated_i = []
    for i in range(0, 8, 2):
        x = inner_points[i]; y = inner_points[i+1]
        rx = x * cos_a - y * sin_a
        ry = x * sin_a + y * cos_a
        rotated_i.extend([pivot_x + rx, pivot_y + ry])
    canvas.coords(satellite_parts[6], *rotated_i)
 
    # Barrel
    barrel_length = 60
    barrel_half_width = 10
    tip_x = pivot_x + cos_a * barrel_length
    tip_y = pivot_y + sin_a * barrel_length
 
    bx1 = pivot_x + (-sin_a) * barrel_half_width
    by1 = pivot_y + cos_a * barrel_half_width
    bx2 = pivot_x + sin_a * barrel_half_width
    by2 = pivot_y + (-cos_a) * barrel_half_width
    tx1 = tip_x + (-sin_a) * barrel_half_width
    ty1 = tip_y + cos_a * barrel_half_width
    tx2 = tip_x + sin_a * barrel_half_width
    ty2 = tip_y + (-cos_a) * barrel_half_width
    canvas.coords(satellite_parts[7], bx1,by1, bx2,by2, tx2,ty2, tx1,ty1)
 
    # Muzzle
    canvas.coords(satellite_parts[8], tip_x-10, tip_y-10, tip_x+10, tip_y+10)
    canvas.coords(satellite_parts[9], tip_x-6, tip_y-6, tip_x+6, tip_y+6)
    canvas.coords(satellite_parts[10], tip_x-4, tip_y-4, tip_x+4, tip_y+4)
 
    barrel_tip_x = tip_x
    barrel_tip_y = tip_y
 
    # ───── LASER LOGIC ─────
    outermost_ring_radius = LIDAR_RADIUS
    outer_hit = abs(closest_dist - outermost_ring_radius) < 6
 
    if closest_debris and is_morphing and outer_hit:
        if not any(b[3] == closest_debris for b in laser_beams):
            core = canvas.create_line(
                barrel_tip_x, barrel_tip_y,
                closest_debris.x, closest_debris.y,
                fill="#ff4444", width=3, tags="laser_beam"
            )
            glow = canvas.create_line(
                barrel_tip_x, barrel_tip_y,
                closest_debris.x, closest_debris.y,
                fill="#ff8888", width=10, tags="laser_beam"
            )
            laser_beams.append((core, glow, sim_time, closest_debris))
 
            # Push debris
            dx = closest_debris.x - px
            dy = closest_debris.y - py
            dist = math.hypot(dx, dy) or 1
            closest_debris.vx += (dx / dist) * LASER_REDIRECT_FORCE * 0.4
            closest_debris.vy += (dy / dist) * LASER_REDIRECT_FORCE * 0.4
 
    # Update laser beams
    new_beams = []
    for core, glow, t, deb in laser_beams:
        age = sim_time - t
        if age < LASER_BEAM_DURATION:
            fade = 1 - (age / LASER_BEAM_DURATION)
            r = int(255 * fade)
            canvas.itemconfig(core, fill=f"#{r:02x}4444")
            canvas.itemconfig(glow, fill=f"#{r:02x}8888")
            canvas.coords(core, barrel_tip_x, barrel_tip_y, deb.x, deb.y)
            canvas.coords(glow, barrel_tip_x, barrel_tip_y, deb.x, deb.y)
            new_beams.append((core, glow, t, deb))
        else:
            canvas.delete(core)
            canvas.delete(glow)
    laser_beams = new_beams
 
    # Lidar fixed parts
    canvas.coords(satellite_parts[12], lidar_x - 14, lidar_y - 9, lidar_x + 14, lidar_y + 9)
    canvas.coords(satellite_parts[13], lidar_x - 5, lidar_y - 5, lidar_x + 5, lidar_y + 5)
 
    # Wobble
    wx = wobble_amplitude_x * math.sin(wobble_freq_x * sim_time * 2 * math.pi) if simulation_running else 0
    wy = wobble_amplitude_y * math.sin(wobble_freq_y * sim_time * 2 * math.pi) if simulation_running else 0
    for item in satellite_parts:
        canvas.tag_raise(item)
        canvas.move(item, wx, wy)
    for item in satellite_parts:
        canvas.move(item, -wx, -wy)
 
    canvas.tag_raise("laser_beam")
    canvas.tag_raise("stars")
 
 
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
            satellite_vel[0] += dx * CENTER_PULL_STRENGTH * pull_factor
            satellite_vel[1] += dy * CENTER_PULL_STRENGTH * pull_factor
 
        satellite_pos[0] += satellite_vel[0]
        satellite_pos[1] += satellite_vel[1]
 
        update_satellite_visual(satellite_pos[0], satellite_pos[1], sim_time)
 
        for deb in debris_list:
            deb.update()
 
        # ── Resolve debris-vs-debris collisions every frame ──
        check_debris_collisions()
 
        # Satellite-vs-debris check (unchanged behavior)
        for deb in debris_list:
            if deb.distance_to(satellite_pos[0], satellite_pos[1]) < deb.size * 0.9 + (SAT_SIZE//2 + 15):
                simulation_running = False
                satellite_vel[0] = satellite_vel[1] = 0
 
    root.after(16, update)
 
update()
root.mainloop()
 