
import math
import random

import pygame

from config import CELL_SIZE, FPS, PANEL_WIDTH, water_level

S = CELL_SIZE

# ---------- palette ----------
GRASS = (104, 172, 74)
GRASS_DARK = (86, 150, 62)
GRASS_LIGHT = (126, 192, 92)
ASPHALT = (58, 58, 70)
ASPHALT_EDGE = (44, 44, 54)
LANE = (232, 214, 140)
OUTLINE = (34, 28, 32)
WALL = (92, 72, 64)
WINDOW = (250, 226, 140)
ROOFS = [(198, 84, 66), (66, 118, 170), (128, 90, 62), (82, 140, 128), (156, 72, 92), (110, 110, 124)]
RIVER = (46, 112, 196)
RIVER_LIGHT = (120, 182, 240)
FLOOD = (54, 126, 214)
TREE = (48, 128, 62)
TREE_LIGHT = (78, 162, 82)

STATUS_COLOURS = {"SAFE": (96, 200, 120), "WATCH": (244, 204, 64),
                  "EVACUATE": (246, 142, 52), "RESTRICTED": (232, 72, 72)}
TEAM_COLOURS = {"T1": (255, 214, 72), "T2": (255, 150, 60), "T3": (96, 206, 255), "T4": (190, 130, 255)}

PANEL_BG = (22, 26, 36)
PANEL_LINE = (48, 56, 74)
TEXT = (226, 230, 240)
TEXT_DIM = (140, 148, 166)
ACCENT = (120, 200, 255)

ALGORITHMS = ["astar", "ucs", "bfs"]
ALLOCATORS = ["csp", "plain", "greedy"]
ALGO_NAMES = {"astar": "A*", "ucs": "UCS", "bfs": "BFS"}
ALLOC_NAMES = {"csp": "CSP (MRV+LCV+FC)", "plain": "Plain backtracking", "greedy": "Greedy baseline"}


def shade(colour, f):
    return tuple(max(0, min(255, int(c * f))) for c in colour)


# ======================================================================
#  Tiles - drawn once into a background surface (the city doesn't move)
# ======================================================================
def draw_grass(surf, x, y, rng):
    pygame.draw.rect(surf, GRASS, (x, y, S, S))
    for _ in range(6):                                   # little grass specks for texture
        px, py = x + rng.randrange(2, S - 4), y + rng.randrange(2, S - 4)
        pygame.draw.rect(surf, rng.choice([GRASS_DARK, GRASS_LIGHT]), (px, py, 2, 2))


def draw_tree(surf, cx, cy, r):
    pygame.draw.circle(surf, shade(TREE, 0.6), (cx + 1, cy + 2), r)        # shadow
    pygame.draw.circle(surf, TREE, (cx, cy), r)
    pygame.draw.circle(surf, TREE_LIGHT, (cx - r // 3, cy - r // 3), r // 2)
    pygame.draw.circle(surf, OUTLINE, (cx, cy), r, 1)


def draw_road(surf, x, y, horizontal, vertical):
    pygame.draw.rect(surf, ASPHALT, (x, y, S, S))
    if horizontal and not vertical:
        pygame.draw.rect(surf, ASPHALT_EDGE, (x, y, S, 3))
        pygame.draw.rect(surf, ASPHALT_EDGE, (x, y + S - 3, S, 3))
        for i in range(2, S, 12):
            pygame.draw.rect(surf, LANE, (x + i, y + S // 2 - 1, 6, 2))
    elif vertical and not horizontal:
        pygame.draw.rect(surf, ASPHALT_EDGE, (x, y, 3, S))
        pygame.draw.rect(surf, ASPHALT_EDGE, (x + S - 3, y, 3, S))
        for i in range(2, S, 12):
            pygame.draw.rect(surf, LANE, (x + S // 2 - 1, y + i, 2, 6))
    else:                                                # crossing: zebra stripes on one side
        for i in range(4, S - 4, 6):
            pygame.draw.rect(surf, (200, 200, 205), (x + i, y + 3, 3, 6))


def draw_house(surf, x, y, rng, roof):
    draw_grass(surf, x, y, rng)
    bx, by, bw = x + 5, y + 4, S - 10
    roof_h, wall_h = 20, 9
    pygame.draw.rect(surf, shade(GRASS, 0.75), (bx + 2, by + 3, bw, roof_h + wall_h))   # shadow
    # wall with door and windows
    pygame.draw.rect(surf, WALL, (bx, by + roof_h, bw, wall_h))
    pygame.draw.rect(surf, shade(WALL, 0.6), (bx + bw // 2 - 2, by + roof_h + 2, 5, wall_h - 2))
    pygame.draw.rect(surf, WINDOW, (bx + 4, by + roof_h + 2, 4, 3))
    pygame.draw.rect(surf, WINDOW, (bx + bw - 8, by + roof_h + 2, 4, 3))
    # gable roof: light half, dark half, ridge line
    pygame.draw.rect(surf, roof, (bx - 1, by, bw + 2, roof_h // 2))
    pygame.draw.rect(surf, shade(roof, 0.78), (bx - 1, by + roof_h // 2, bw + 2, roof_h - roof_h // 2))
    pygame.draw.line(surf, shade(roof, 1.2), (bx, by + 2), (bx + bw, by + 2))
    pygame.draw.line(surf, shade(roof, 0.55), (bx - 1, by + roof_h // 2), (bx + bw, by + roof_h // 2))
    pygame.draw.rect(surf, OUTLINE, (bx - 1, by, bw + 2, roof_h + wall_h), 1)
    if rng.random() < 0.35:
        draw_tree(surf, x + S - 6, y + S - 6, 5)


def draw_hospital(surf, x, y, rng):
    draw_grass(surf, x, y, rng)
    bx, by, bw, bh = x + 3, y + 3, S - 6, S - 8
    pygame.draw.rect(surf, shade(GRASS, 0.75), (bx + 2, by + 3, bw, bh))
    pygame.draw.rect(surf, (236, 236, 242), (bx, by, bw, bh))
    pygame.draw.rect(surf, (200, 200, 212), (bx, by + bh - 7, bw, 7))
    cx, cy = bx + bw // 2, by + (bh - 7) // 2
    pygame.draw.rect(surf, (220, 50, 56), (cx - 7, cy - 2, 14, 5))
    pygame.draw.rect(surf, (220, 50, 56), (cx - 2, cy - 7, 5, 14))
    pygame.draw.rect(surf, OUTLINE, (bx, by, bw, bh), 1)


def draw_shelter(surf, x, y, rng, font):
    pygame.draw.rect(surf, (196, 176, 132), (x, y, S, S))                     # paved plaza
    for i in range(0, S, 8):
        pygame.draw.line(surf, (176, 156, 116), (x + i, y), (x + i, y + S))
    bx, by, bw, bh = x + 4, y + 6, S - 8, S - 12
    pygame.draw.rect(surf, (40, 150, 96), (bx, by, bw, bh // 2))
    pygame.draw.rect(surf, (30, 118, 76), (bx, by + bh // 2, bw, bh - bh // 2))
    pygame.draw.rect(surf, OUTLINE, (bx, by, bw, bh), 1)
    label = font.render("S", True, (255, 255, 255))
    surf.blit(label, label.get_rect(center=(x + S // 2, y + S // 2)))


def draw_base(surf, x, y, rng):
    pygame.draw.rect(surf, (150, 150, 158), (x, y, S, S))                     # concrete pad
    pygame.draw.rect(surf, (128, 128, 136), (x, y, S, S), 2)
    pygame.draw.rect(surf, (238, 196, 64), (x + 4, y + S - 6, S - 8, 2))      # yellow line
    pygame.draw.rect(surf, (90, 94, 108), (x + 6, y + 4, S - 12, 12))         # garage
    pygame.draw.rect(surf, OUTLINE, (x + 6, y + 4, S - 12, 12), 1)


def build_background(env, small_font):
    surf = pygame.Surface((env.cols * S, env.rows * S))
    road = lambda r, c: 0 <= r < env.rows and 0 <= c < env.cols and env.grid[r][c] == "."
    for r in range(env.rows):
        for c in range(env.cols):
            x, y = c * S, r * S
            rng = random.Random(r * 1000 + c)              # same look every run
            ch = env.grid[r][c]
            if ch == ".":
                draw_road(surf, x, y, road(r, c - 1) or road(r, c + 1), road(r - 1, c) or road(r + 1, c))
            elif ch == "H":
                draw_house(surf, x, y, rng, ROOFS[(r * 7 + c * 3) % len(ROOFS)])
            elif ch == "+":
                draw_hospital(surf, x, y, rng)
            elif ch == "S":
                draw_shelter(surf, x, y, rng, small_font)
            elif ch == "B":
                draw_base(surf, x, y, rng)
            else:
                pygame.draw.rect(surf, RIVER, (x, y, S, S))
    return surf


# ======================================================================
#  Things that change every frame
# ======================================================================
def draw_water(screen, env, t):
    """River waves + floodwater whose darkness shows depth."""
    layer = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
    for r in range(env.rows):
        for c in range(env.cols):
            d = env.water[r, c]
            x, y = c * S, r * S
            river = env.river[r, c]
            if not river and d < 0.1:
                continue
            if river:
                alpha = 0
            elif d < 0.3:
                alpha = 105
            elif d < 0.6:
                alpha = 165
            else:
                alpha = 215
            if alpha:
                pygame.draw.rect(layer, (*FLOOD, alpha), (x, y, S, S))
            # animated wave highlights
            for k in range(3):
                wy = y + 7 + k * 12
                off = int((t * 18 + r * 9 + k * 13) % S)
                wx = x + off - 8
                pygame.draw.line(layer, (*RIVER_LIGHT, 200 if river else alpha),
                                 (max(x, wx), wy), (min(x + S - 1, wx + 9), wy), 2)
    screen.blit(layer, (0, 0))


def draw_grid(screen, env):
    """Thin lines between cells so the 15 x 15 grid is visible (toggle with L)."""
    layer = pygame.Surface((env.cols * S, env.rows * S), pygame.SRCALPHA)
    for c in range(env.cols + 1):
        pygame.draw.line(layer, (12, 14, 22, 110), (c * S, 0), (c * S, env.rows * S))
    for r in range(env.rows + 1):
        pygame.draw.line(layer, (12, 14, 22, 110), (0, r * S), (env.cols * S, r * S))
    screen.blit(layer, (0, 0))


def hovered_cell(env):
    """(row, col) under the mouse, or None when the mouse is off the map."""
    x, y = pygame.mouse.get_pos()
    if 0 <= x < env.cols * S and 0 <= y < env.rows * S:
        return y // S, x // S
    return None


def draw_hover(screen, env, font):
    cell = hovered_cell(env)
    if cell is None:
        return
    r, c = cell
    pygame.draw.rect(screen, (255, 255, 255), (c * S, r * S, S, S), 2)
    label = font.render(f"{r},{c}", True, (255, 255, 255))
    box = pygame.Rect(c * S + 2, r * S + S - label.get_height() - 3, label.get_width() + 4, label.get_height() + 1)
    pygame.draw.rect(screen, OUTLINE, box)
    screen.blit(label, (box.x + 2, box.y))


def zone_rect(zone):
    rows = [r for r, _ in zone.cells]
    cols = [c for _, c in zone.cells]
    return pygame.Rect(min(cols) * S, min(rows) * S, (max(cols) - min(cols) + 1) * S, (max(rows) - min(rows) + 1) * S)


def draw_zones(screen, env, font):
    for zone in env.zones:
        rect = zone_rect(zone).inflate(-2, -2)
        colour = STATUS_COLOURS[zone.status]
        pygame.draw.rect(screen, colour, rect, 1 if zone.status == "SAFE" else 3)
        label = font.render(zone.zone_id + (" !" if zone.high_priority else ""), True, OUTLINE)
        tag = pygame.Rect(rect.x, rect.y, label.get_width() + 8, label.get_height() + 2)
        pygame.draw.rect(screen, colour, tag)
        screen.blit(label, (tag.x + 4, tag.y + 1))


def centre(cell):
    return cell[1] * S + S // 2, cell[0] * S + S // 2


def draw_routes(screen, sim, font, t):
    for path in sim.routes.values():
        if len(path) < 2:
            continue
        points = [centre(c) for c in path]
        pygame.draw.lines(screen, OUTLINE, False, points, 6)
        pygame.draw.lines(screen, (255, 236, 120), False, points, 2)
        # a dot travelling along the route shows the direction of movement
        i = int(t * 4) % len(points)
        pygame.draw.circle(screen, (255, 255, 255), points[i], 3)
    for group in sim.router.groups.values():
        if group.done:
            continue
        x, y = centre(group.position)
        colour = (232, 72, 72) if group.stuck else (255, 236, 120)
        pygame.draw.circle(screen, OUTLINE, (x, y), 11)
        pygame.draw.circle(screen, colour, (x, y), 9)
        label = font.render("!" if group.stuck else str(group.people), True, OUTLINE)
        screen.blit(label, label.get_rect(center=(x, y)))


def draw_vehicle(screen, team, x, y):
    colour = TEAM_COLOURS.get(team.team_id, (230, 230, 230))
    if not team.available:
        colour = (110, 110, 118)
    if team.vehicle == "truck":
        pygame.draw.rect(screen, OUTLINE, (x - 9, y - 6, 18, 12))
        pygame.draw.rect(screen, colour, (x - 8, y - 5, 11, 10))
        pygame.draw.rect(screen, shade(colour, 0.7), (x + 3, y - 4, 5, 8))
    else:
        hull = [(x - 9, y - 4), (x + 5, y - 4), (x + 10, y), (x + 5, y + 4), (x - 9, y + 4)]
        pygame.draw.polygon(screen, colour, hull)
        pygame.draw.polygon(screen, OUTLINE, hull, 1)
        pygame.draw.rect(screen, (255, 255, 255), (x - 4, y - 2, 5, 4))


def dashed_line(screen, colour, start, end, dash=6):
    x1, y1 = start
    x2, y2 = end
    length = max(1, math.hypot(x2 - x1, y2 - y1))
    for i in range(0, int(length), dash * 2):
        a, b = i / length, min(1, (i + dash) / length)
        pygame.draw.line(screen, colour, (x1 + (x2 - x1) * a, y1 + (y2 - y1) * a),
                         (x1 + (x2 - x1) * b, y1 + (y2 - y1) * b), 2)


def draw_teams(screen, env, assignment):
    zones = {z.zone_id: z for z in env.zones}
    at_base = {}
    for team in env.teams:
        slot = at_base.get(team.base, 0)
        at_base[team.base] = slot + 1
        x = team.base[1] * S + S // 2 + (-9 if slot == 0 else 9)
        y = team.base[0] * S + S - 12
        for zid, tid in assignment.items():
            if tid == team.team_id and zid in zones:
                dashed_line(screen, TEAM_COLOURS.get(tid, TEXT), (x, y), centre(zones[zid].centre))
        draw_vehicle(screen, team, x, y)


# ======================================================================
#  Side panel
# ======================================================================
class Panel:
    def __init__(self, x, height, fonts):
        self.x, self.height = x, height
        self.title, self.font, self.small = fonts

    def draw(self, screen, sim, playing):
        pygame.draw.rect(screen, PANEL_BG, (self.x, 0, PANEL_WIDTH, self.height))
        pygame.draw.line(screen, PANEL_LINE, (self.x, 0), (self.x, self.height), 2)
        self.y = 14
        env, m = sim.env, sim.router.metrics
        self.text("FLOOD RESPONSE SIM", self.title, ACCENT)
        self.text(f"{env.name}   step {env.time}/{env.steps}   {'PLAYING' if playing else 'PAUSED'}",
                  self.small, TEXT_DIM)
        self.gap()

        self.header(f"ROUTING  -  {ALGO_NAMES[sim.router.algorithm]}")
        self.pair("Nodes expanded", m.nodes_expanded)
        self.pair("Routes / replans", f"{m.routes_planned} / {m.replans}")
        self.pair("People evacuated", m.evacuated)
        self.gap()

        last = sim.allocator.last
        self.header(f"ALLOCATION  -  {ALLOC_NAMES[sim.allocator.method]}")
        if last:
            self.pair("Priority zones covered", f"{last['priority_covered']}/{last['priority_total']}")
            self.pair("Constraint violations", last["violations"],
                      (232, 72, 72) if last["violations"] else (96, 200, 120))
            self.pair("Failed assignments", last["failed_assignments"])
        else:
            self.text("No zones need a team yet", self.small, TEXT_DIM)
        self.gap()

        self.header("ZONES  (knowledge base)")
        for z in env.zones:
            colour = STATUS_COLOURS[z.status]
            pygame.draw.rect(screen, colour, (self.x + 16, self.y + 3, 10, 10))
            team = sim.allocator.assignment.get(z.zone_id)
            line = f"{z.zone_id} {z.status:<10} {z.reason if z.status != 'SAFE' else ''}"
            self.text(line, self.small, TEXT, indent=32, advance=False)
            if team:
                t = self.small.render(team, True, TEAM_COLOURS.get(team, TEXT))
                screen.blit(t, (self.x + PANEL_WIDTH - 40, self.y))
            self.y += 17
        self.gap()

        self.header("RESCUE TEAMS")
        for team in env.teams:
            zone = next((z for z, t in sim.allocator.assignment.items() if t == team.team_id), None)
            jobs = [z for z, t in sim.allocator.assignment.items() if t == team.team_id]
            where = "unavailable" if not team.available else ("-> " + ", ".join(jobs) if zone else "standing by")
            self.text(f"{team.team_id} {team.vehicle:<5} {where}", self.small,
                      TEAM_COLOURS.get(team.team_id, TEXT) if team.available else TEXT_DIM)

        self.gap()
        self.header("CELL UNDER MOUSE")
        cell = hovered_cell(env)
        if cell:
            r, c = cell
            depth = env.water[r, c]
            kind = "river" if env.river[r, c] else env.kind(cell)
            zone = next((z.zone_id for z in env.zones if cell in z.cells), "-")
            self.text(f"({r}, {c})  {kind:<8} zone {zone}", self.small, TEXT)
            self.text(f"water {depth:.2f} m  {water_level(depth)}   height {env.elevation[r, c]}", self.small, TEXT_DIM)
        else:
            self.text("Point at the map to inspect a cell", self.small, TEXT_DIM)

        self.y = self.height - 40
        self.text("SPACE play/pause  N step  R reset  L grid", self.small, TEXT_DIM)
        self.text("1-4 scenario   A search   G allocator", self.small, TEXT_DIM)

    # small layout helpers
    def text(self, s, font, colour, indent=16, advance=True):
        pygame.display.get_surface().blit(font.render(s, True, colour), (self.x + indent, self.y))
        if advance:
            self.y += font.get_linesize() + 2

    def header(self, s):
        self.text(s, self.font, ACCENT)
        pygame.draw.line(pygame.display.get_surface(), PANEL_LINE,
                         (self.x + 16, self.y), (self.x + PANEL_WIDTH - 16, self.y))
        self.y += 6

    def pair(self, label, value, colour=TEXT):
        screen = pygame.display.get_surface()
        screen.blit(self.small.render(label, True, TEXT_DIM), (self.x + 16, self.y))
        v = self.small.render(str(value), True, colour)
        screen.blit(v, (self.x + PANEL_WIDTH - 16 - v.get_width(), self.y))
        self.y += 18

    def gap(self):
        self.y += 8


# ======================================================================
#  Main window loop
# ======================================================================
def load_fonts():
    name = "menlo,consolas,dejavusansmono,couriernew"
    return (pygame.font.SysFont(name, 18, bold=True),
            pygame.font.SysFont(name, 14, bold=True),
            pygame.font.SysFont(name, 12))


def draw_frame(screen, sim, background, panel, fonts, t, playing, show_grid=True):
    screen.blit(background, (0, 0))
    draw_water(screen, sim.env, t)
    if show_grid:
        draw_grid(screen, sim.env)
    draw_zones(screen, sim.env, fonts[2])
    draw_routes(screen, sim, fonts[2], t)
    draw_teams(screen, sim.env, sim.allocator.assignment)
    draw_hover(screen, sim.env, fonts[2])
    panel.draw(screen, sim, playing)


def run(make_simulation, scenarios, start=1):
    """make_simulation(path, algorithm, allocator) -> a Simulation with .step(), .env, .router, .allocator, .routes"""
    pygame.init()
    fonts = load_fonts()
    scenario, algo, alloc = start, "astar", "csp"
    sim = make_simulation(scenarios[scenario], algo, alloc)
    width, height = sim.env.cols * S + PANEL_WIDTH, sim.env.rows * S
    screen = pygame.display.set_mode((width, height))
    pygame.display.set_caption("Flood Response Simulator")
    background = build_background(sim.env, fonts[1])
    panel = Panel(sim.env.cols * S, height, fonts)
    clock = pygame.time.Clock()
    playing, since_step, show_grid = False, 0.0, True

    def restart():
        nonlocal sim, background, playing
        sim = make_simulation(scenarios[scenario], algo, alloc)
        background = build_background(sim.env, fonts[1])
        playing = False

    running = True
    while running:
        dt = clock.tick(30) / 1000
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    playing = not playing
                elif event.key == pygame.K_n:
                    sim.step()
                elif event.key == pygame.K_r:
                    restart()
                elif event.key == pygame.K_l:
                    show_grid = not show_grid
                elif pygame.K_1 <= event.key <= pygame.K_4 and event.key - pygame.K_1 < len(scenarios):
                    scenario = event.key - pygame.K_1
                    restart()
                elif event.key == pygame.K_a:
                    algo = ALGORITHMS[(ALGORITHMS.index(algo) + 1) % len(ALGORITHMS)]
                    restart()
                elif event.key == pygame.K_g:
                    alloc = ALLOCATORS[(ALLOCATORS.index(alloc) + 1) % len(ALLOCATORS)]
                    restart()
        if playing:
            since_step += dt
            if since_step >= 1 / FPS:
                since_step = 0
                sim.step()
                if sim.finished:
                    playing = False
        draw_frame(screen, sim, background, panel, fonts, pygame.time.get_ticks() / 1000, playing, show_grid)
        pygame.display.flip()
    pygame.quit()