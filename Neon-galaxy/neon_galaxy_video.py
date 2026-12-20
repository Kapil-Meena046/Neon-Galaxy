import colorsys
import math
import random
import turtle


def setup_screen(width=900, height=700):
    screen = turtle.Screen()
    screen.setup(width, height)
    screen.bgcolor("#05050d")
    screen.title("Neon Galaxy")
    screen.tracer(0)
    return screen


def neon_color(hue, saturation=0.95, value=1.0):
    r, g, b = colorsys.hsv_to_rgb(hue % 1.0, saturation, value)
    return (int(r * 255), int(g * 255), int(b * 255))


def draw_dot(t, x, y, size, color):
    t.goto(x, y)
    t.dot(size, color)


def draw_stars(t, count=220, max_x=430, max_y=330):
    for _ in range(count):
        x = random.randint(-max_x, max_x)
        y = random.randint(-max_y, max_y)
        size = random.choice([2, 3, 4])
        hue = random.choice([0.55, 0.78, 0.92, 0.12])
        brightness = random.uniform(0.45, 0.9)
        draw_dot(t, x, y, size, neon_color(hue, 0.5, brightness))


def draw_spiral_galaxy(t, arms=4, points_per_arm=350, max_radius=290, tilt=0.58):
    golden_angle = math.pi * (3 - math.sqrt(5))

    # Glowing galactic core
    for i in range(160):
        r = (i / 160) ** 1.4 * 45
        angle = i * golden_angle
        x = r * math.cos(angle)
        y = r * math.sin(angle) * tilt
        hue = 0.08 + (1 - i / 160) * 0.06
        size = max(3, int(12 * (1 - i / 160)) + 2)
        draw_dot(t, x, y, size, neon_color(hue, 0.65, 1.0))

    # Neon spiral arms and cosmic dust
    for arm in range(arms):
        base_angle = (2 * math.pi / arms) * arm
        for step in range(points_per_arm):
            progress = step / points_per_arm
            radius = 20 + (progress**0.82) * max_radius
            twist = progress * 4.4
            spread = random.gauss(0, 0.16 + progress * 0.22)
            angle = base_angle + twist + spread

            x = radius * math.cos(angle)
            y = radius * math.sin(angle) * tilt

            # Shift hue from cyan/magenta near the center to violet/pink/blue outward
            hue = (0.52 + arm * 0.14 + progress * 0.35 + random.uniform(-0.04, 0.04)) % 1.0
            glow_size = random.choice([4, 6, 9, 13]) if random.random() < 0.22 else random.choice([3, 4, 5])
            glow_color = neon_color(hue, 0.95, random.uniform(0.75, 1.0))
            draw_dot(t, x, y, glow_size, glow_color)

            # Brighter star/dust core inside larger neon glows
            if glow_size >= 6:
                core_color = neon_color(hue, 0.3, 1.0)
                draw_dot(t, x, y, max(2, glow_size // 3), core_color)


def main():
    screen = setup_screen()
    turtle.colormode(255)

    artist = turtle.Turtle()
    artist.hideturtle()
    artist.penup()
    artist.speed(0)

    draw_stars(artist)
    draw_spiral_galaxy(artist)

    screen.update()
    screen.exitonclick()


if __name__ == "__main__":
    main()
