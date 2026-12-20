
import cv2
import numpy as np
import math
import random
import colorsys
import time

# ==========================================
# NEON SPIRAL GALAXY - LIVE ANIMATION
# ==========================================

WIDTH = 1280
HEIGHT = 720

FPS = 30
DURATION = 7.8

TOTAL_FRAMES = int(FPS * DURATION)

CENTER_X = WIDTH // 2
CENTER_Y = HEIGHT // 2

random.seed(42)

# ==========================================
# CREATE WINDOW
# ==========================================

WINDOW = "NEON SPIRAL GALAXY"

cv2.namedWindow(WINDOW, cv2.WINDOW_NORMAL)
cv2.resizeWindow(WINDOW, WIDTH, HEIGHT)

# ==========================================
# COLOR GENERATOR
# ==========================================

def neon_color(hue, saturation=0.95):

    r, g, b = colorsys.hsv_to_rgb(
        hue, saturation, 1.0
    )

    return (
        int(b * 255),
        int(g * 255),
        int(r * 255)
    )


# ==========================================
# GALAXY PARTICLES
# ==========================================

particles = []

# Bright golden core first
for _ in range(350):

    radius = abs(random.gauss(0, 23))
    angle = random.uniform(0, 2 * math.pi)

    x = radius * math.cos(angle)
    y = radius * math.sin(angle) * 0.55

    particles.append((
        x, y,
        random.uniform(2, 5),
        neon_color(0.12, 0.6)
    ))


# Four spiral arms
NUM_ARMS = 4
PARTICLES_PER_ARM = 1200

TILT = 0.55
ROTATION = math.radians(-22)

for arm in range(NUM_ARMS):

    base_angle = (
        2 * math.pi / NUM_ARMS
    ) * arm

    for i in range(PARTICLES_PER_ARM):

        progress = i / PARTICLES_PER_ARM

        radius = (
            progress * 260
            + random.gauss(0, 10 * progress)
        )

        twist = progress * 4.2

        scatter = random.gauss(
            0,
            0.25 * (1 - progress * 0.4)
        )

        theta = base_angle + twist + scatter

        raw_x = radius * math.cos(theta)
        raw_y = radius * math.sin(theta) * TILT

        x = (
            raw_x * math.cos(ROTATION)
            - raw_y * math.sin(ROTATION)
        )

        y = (
            raw_x * math.sin(ROTATION)
            + raw_y * math.cos(ROTATION)
        )

        hue = (0.08 - progress * 0.55) % 1.0

        size = random.uniform(1.2, 3.5) * (
            1.2 - progress * 0.5
        )

        particles.append((
            x, y,
            size,
            neon_color(hue)
        ))


# ==========================================
# BACKGROUND STARS
# ==========================================

stars = []

for _ in range(350):

    stars.append((
        random.randint(0, WIDTH - 1),
        random.randint(0, HEIGHT - 1),
        random.randint(70, 190)
    ))


# ==========================================
# DRAW GLOWING PARTICLE
# ==========================================

glow = np.zeros(
    (HEIGHT, WIDTH, 3),
    dtype=np.uint8
)

core = np.zeros_like(glow)


def draw_particle(x, y, size, color):

    x = int(CENTER_X + x)
    y = int(CENTER_Y + y)

    if not (
        0 <= x < WIDTH
        and 0 <= y < HEIGHT
    ):
        return

    outer = tuple(int(c * 0.20) for c in color)
    middle = tuple(int(c * 0.55) for c in color)

    cv2.circle(
        glow, (x, y),
        max(2, int(size * 3)),
        outer, -1, cv2.LINE_AA
    )

    cv2.circle(
        glow, (x, y),
        max(1, int(size * 1.5)),
        middle, -1, cv2.LINE_AA
    )

    cv2.circle(
        core, (x, y),
        max(1, int(size * 0.65)),
        color, -1, cv2.LINE_AA
    )


# ==========================================
# PROGRESS INTERFACE
# ==========================================

def draw_interface(frame, percent):

    font = cv2.FONT_HERSHEY_SIMPLEX

    title = f"GENERATING GALAXY... {percent}%"

    size = cv2.getTextSize(
        title, font, 0.65, 2
    )[0]

    cv2.putText(
        frame,
        title,
        (
            (WIDTH - size[0]) // 2,
            HEIGHT - 65
        ),
        font,
        0.65,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    filled = percent // 2

    bar = (
        "["
        + "#" * filled
        + "-" * (50 - filled)
        + "]"
    )

    bar_size = cv2.getTextSize(
        bar,
        cv2.FONT_HERSHEY_PLAIN,
        1.2,
        1
    )[0]

    cv2.putText(
        frame,
        bar,
        (
            (WIDTH - bar_size[0]) // 2,
            HEIGHT - 30
        ),
        cv2.FONT_HERSHEY_PLAIN,
        1.2,
        (255, 255, 255),
        1,
        cv2.LINE_AA
    )


# ==========================================
# LIVE ANIMATION
# ==========================================

print("INITIALIZING NEON GALAXY...")

total_particles = len(particles)

BLACK_FRAMES = 12

ANIMATION_FRAMES = TOTAL_FRAMES - BLACK_FRAMES

particles_per_frame = math.ceil(
    total_particles / ANIMATION_FRAMES
)

particle_index = 0

# Black opening
black = np.zeros(
    (HEIGHT, WIDTH, 3),
    dtype=np.uint8
)

for _ in range(BLACK_FRAMES):

    cv2.imshow(WINDOW, black)

    if cv2.waitKey(25) & 0xFF in (27, ord('q')):
        cv2.destroyAllWindows()
        raise SystemExit


# ==========================================
# GENERATE GALAXY LIVE
# ==========================================

for frame_number in range(ANIMATION_FRAMES):

    start_time = time.time()

    percent = min(
        100,
        int((frame_number + 1) / ANIMATION_FRAMES * 100)
    )

    # Add new particles
    end_index = min(
        particle_index + particles_per_frame,
        total_particles
    )

    for i in range(particle_index, end_index):

        x, y, size, color = particles[i]

        draw_particle(x, y, size, color)

    particle_index = end_index

    # Glow effect
    blurred = cv2.GaussianBlur(
        glow,
        (0, 0),
        8
    )

    frame = cv2.addWeighted(
        blurred, 1.3,
        core, 1.0,
        0
    )

    # Background stars
    for sx, sy, brightness in stars:

        cv2.circle(
            frame,
            (sx, sy),
            1,
            (brightness, brightness, brightness),
            -1
        )

    # Progress display
    draw_interface(frame, percent)

    # Display live animation
    cv2.imshow(WINDOW, frame)

    # Keep approximately 30 FPS
    elapsed = time.time() - start_time

    wait = max(
        1,
        int(1000 / FPS - elapsed * 1000)
    )

    key = cv2.waitKey(wait) & 0xFF

    if key == 27 or key == ord('q'):
        break

    # Detect window closure
    if cv2.getWindowProperty(
        WINDOW,
        cv2.WND_PROP_VISIBLE
    ) < 1:
        break

    if percent % 10 == 0:
        print(f"Galaxy: {percent}%")


# ==========================================
# FINAL GALAXY
# ==========================================

if particle_index >= total_particles:

    blurred = cv2.GaussianBlur(
        glow,
        (0, 0),
        8
    )

    final_frame = cv2.addWeighted(
        blurred, 1.3,
        core, 1.0,
        0
    )

    for sx, sy, brightness in stars:

        cv2.circle(
            final_frame,
            (sx, sy),
            1,
            (brightness, brightness, brightness),
            -1
        )

    cv2.putText(
        final_frame,
        "GALAXY GENERATED 100%",
        (WIDTH // 2 - 190, HEIGHT - 45),
        cv2.FONT_HERSHEY_SIMPLEX,
        0.7,
        (255, 255, 255),
        2,
        cv2.LINE_AA
    )

    cv2.imshow(WINDOW, final_frame)

    print("GALAXY GENERATED SUCCESSFULLY!")

    print("Press Q or ESC to close.")

    # Keep final galaxy visible
    while True:

        key = cv2.waitKey(100) & 0xFF

        if key in (ord('q'), 27):
            break

        if cv2.getWindowProperty(
            WINDOW,
            cv2.WND_PROP_VISIBLE
        ) < 1:
            break


cv2.destroyAllWindows()
