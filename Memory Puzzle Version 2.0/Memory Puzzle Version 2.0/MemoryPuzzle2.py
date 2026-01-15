import random, pygame, sys, os, math, json, datetime
from pygame.locals import *
import easygui 



#Base Game Confiduration
FPS = 30 #Game frames per second
WindowWidth = 1920  #Window width
WindowHeight = 1080  #Window height
RevealSpeed = 8 #Sliding and cover (smaller -> smoother/slower)
BoxSize = 100 #Box height and width (Pixels)
GapSize = 34  #Gap size between boxes (Pixels)

#Board Configuration (defaults; can be overridden by difficulty)
BoardWidth = 4 #Number of columns
BoardHeight = 4 #Number of rows
assert(BoardWidth * BoardHeight) % 2 == 0, 'Board needs even number of boxes set' #Ensures board is evenly set or program crashes
XMargin = int((WindowWidth - (BoardWidth * (BoxSize + GapSize))) / 2)
YMargin = int((WindowHeight - (BoardHeight * (BoxSize + GapSize))) / 2)

#Color Configuration (R,G,B)
Gray = (100,100,100)
Red = (255,0,0)
Blue = (0,0,255)
Yellow = (255,255,0)
DarkPurple = (102,0,102)
Orange = (255, 128, 0)
White = (255,255,255)
Green = (0,255,0)
Magenta = (255,51,153)
LimeGreen = (229,255,204)
LightBlue = (204, 229, 255)
Black = (0, 0, 0)
BeigeYellow = (235, 187, 110)
Teal = (0, 150, 136)
Gold = (255, 215, 0)

BackgroundColor = Gray
LightBackGroundColor = BeigeYellow
BoxColor = Black
BoxHighlightColor = LightBlue

# Visual theme / palette configuration
PALETTES = {
    'normal': {
        'BackgroundColor': Gray,
        'LightBackGroundColor': BeigeYellow,
        'BoxColor': Black,
        'BoxHighlightColor': LightBlue,
    },
    'high_contrast': {
        'BackgroundColor': Black,
        'LightBackGroundColor': White,
        'BoxColor': White,
        'BoxHighlightColor': Gold,
    },
    'dark': {
        'BackgroundColor': (15, 15, 24),
        'LightBackGroundColor': (46, 46, 64),
        'BoxColor': (235, 235, 245),
        'BoxHighlightColor': (102, 187, 255),
    },
}

CURRENT_PALETTE_KEY = 'normal'

# Difficulty configuration
# Each difficulty can tweak board size, reveal speed, click limits, and match rules.
DIFFICULTIES = [
    {
        'key': 'normal',
        'label': 'Normal',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',  # shape and color must match
    },
    {
        'key': 'big_grid',
        'label': 'Big Grid',
        'board_w': 6,
        'board_h': 6,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
    },
    {
        'key': 'limited_clicks',
        'label': 'Limited Clicks',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': 40,  # total card flips allowed
        'match_mode': 'both',
    },
    {
        'key': 'shape_match',
        'label': 'Shape Match',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'shape',
    },
    {
        'key': 'timed_sprint',
        'label': 'Timed Sprint',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'time_limit': 60,  # seconds to clear the board
    },
    {
        'key': 'daily',
        'label': 'Daily Challenge',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'time_limit': 60,  # one-minute daily puzzle
    },
    {
        'key': 'endless',
        'label': 'Endless Marathon',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'endless': True,
    },
    {
        'key': 'preview',
        'label': 'Memory Preview',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'preview_ms': 2500,  # fully reveal the board briefly at start
    },
    {
        'key': 'fog_of_war',
        'label': 'Fog of War',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'fog_mistakes': 3,  # lose after this many mismatches
    },
    {
        'key': 'combo_chain',
        'label': 'Combo Chain',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'combo_mode': True,
    },
    {
        'key': 'decoy_tiles',
        'label': 'Decoy Tiles',
        'board_w': 4,
        'board_h': 4,
        'reveal_speed': 8,
        'click_limit': None,
        'match_mode': 'both',
        'decoy_tiles': 4,  # a few tiles that can never be matched
    },
]

CURRENT_DIFFICULTY_KEY = 'normal'
CURRENT_CLICK_LIMIT = None
CURRENT_MATCH_MODE = 'both'
COLOR_MATCH_RENDER_COLOR = None

# Per-mode extra configuration (populated by apply_difficulty)
CURRENT_TIME_LIMIT = None          # seconds; for Timed Sprint
CURRENT_PREVIEW_MS = None          # ms; for Memory Preview
CURRENT_FOG_MISTAKE_LIMIT = None   # mismatches allowed in Fog of War
CURRENT_COMBO_MODE = False         # enable combo counter overlay
CURRENT_ENDLESS_MODE = False       # Endless Marathon flag
CURRENT_DECOY_TILES = 0            # number of decoy tiles on the board
DECOY_POSITIONS = set()            # set of (x, y) coords that are decoys

# Global animation speed tuning (multiplier applied to per-mode base speed)
ANIM_SPEED_MODE = 'normal'  # 'normal', 'fast', 'very_fast'
ANIM_SPEED_MULTIPLIERS = {
    'normal': 1.0,
    'fast': 1.25,
    'very_fast': 1.5,
}

#Game Objects
Donut = 'donut'
Square = 'square'
Diamond = 'diamond'
Lines = 'lines'
Oval = 'oval'
Star = 'star'
Triangle = 'triangle'
Hexagon = 'hexagon'
Cross = 'cross'

AllShapes = (Donut, Square, Diamond, Lines, Oval, Star, Triangle, Hexagon, Cross)
AllColors = (Red, Blue, Yellow, DarkPurple, Magenta, LimeGreen, LightBlue, Teal, Gold)
assert len(AllShapes) * len(AllColors) * 2 >= BoardWidth * BoardHeight, "Board Size exceeds number of defined shapes and colors"
pygame.display.set_caption("Wheria: The Memory Puzzle Game!")

# Optional sounds (place these next to this script). If missing, they're silently ignored.
CLICK_SOUND = None
WIN_SOUND = None
SPLASH_SOUND = None
SOUND_ENABLED = True

# Master volumes for sound effects (0.0 - 1.0)
CLICK_VOLUME = 0.6
WIN_VOLUME = 0.6
SPLASH_VOLUME = 0.6

# Global start tick for gameplay stopwatch (ms) and timer font
GAME_START_TICKS = None
TIMER_FONT = None

# Persistent best-time records per mode (saved to disk)
BEST_TIMES_PATH = os.path.join(os.path.dirname(__file__), 'best_times.json')
BEST_TIMES = {}

# Persistent user settings (palette, sound, animation speed, last difficulty)
SETTINGS_PATH = os.path.join(os.path.dirname(__file__), 'settings.json')



def apply_palette(key):
    """Apply a named palette to global colors."""
    global BackgroundColor, LightBackGroundColor, BoxColor, BoxHighlightColor, CURRENT_PALETTE_KEY
    cfg = PALETTES.get(key)
    if not cfg:
        cfg = PALETTES['normal']
        key = 'normal'
    BackgroundColor = cfg['BackgroundColor']
    LightBackGroundColor = cfg['LightBackGroundColor']
    BoxColor = cfg['BoxColor']
    BoxHighlightColor = cfg['BoxHighlightColor']
    CURRENT_PALETTE_KEY = key


def primary_text_color():
    """High-visibility primary text color based on current palette."""
    if CURRENT_PALETTE_KEY == 'dark':
        return White
    if CURRENT_PALETTE_KEY == 'high_contrast':
        return Black
    return BoxColor


def secondary_text_color():
    """Secondary text color tuned for readability per palette."""
    if CURRENT_PALETTE_KEY == 'dark':
        return (200, 200, 230)
    if CURRENT_PALETTE_KEY == 'high_contrast':
        return Black
    return DarkPurple


def load_best_times():
    """Load best times per mode from disk into BEST_TIMES.

    The JSON file maps mode keys (e.g. 'normal') to float seconds.
    """
    global BEST_TIMES
    try:
        with open(BEST_TIMES_PATH, 'r') as f:
            data = json.load(f)
        if isinstance(data, dict):
            BEST_TIMES = {str(k): float(v) for k, v in data.items()}
        else:
            BEST_TIMES = {}
    except Exception:
        BEST_TIMES = {}


def save_best_times():
    """Persist BEST_TIMES to disk as JSON. Fail silently if writing fails."""
    try:
        with open(BEST_TIMES_PATH, 'w') as f:
            json.dump(BEST_TIMES, f)
    except Exception:
        pass


def load_settings():
    """Load persisted user settings (sound, palette, animation, difficulty).

    Missing or invalid files fall back to in-code defaults.
    """
    global SOUND_ENABLED, CURRENT_PALETTE_KEY, ANIM_SPEED_MODE, CURRENT_DIFFICULTY_KEY
    try:
        with open(SETTINGS_PATH, 'r') as f:
            data = json.load(f)
        if not isinstance(data, dict):
            return
        # sound on/off
        if 'sound_enabled' in data:
            SOUND_ENABLED = bool(data['sound_enabled'])
        # palette key
        key = data.get('palette')
        if isinstance(key, str) and key in PALETTES:
            CURRENT_PALETTE_KEY = key
        # animation speed key
        anim = data.get('anim_speed')
        if isinstance(anim, str) and anim in ANIM_SPEED_MULTIPLIERS:
            ANIM_SPEED_MODE = anim
        # last-used difficulty key
        diff = data.get('difficulty')
        if isinstance(diff, str):
            for d in DIFFICULTIES:
                if d['key'] == diff:
                    CURRENT_DIFFICULTY_KEY = diff
                    break
    except Exception:
        # Ignore errors and keep defaults
        return


def save_settings():
    """Persist user settings to settings.json. Fail silently on error."""
    payload = {
        'sound_enabled': bool(SOUND_ENABLED),
        'palette': CURRENT_PALETTE_KEY,
        'anim_speed': ANIM_SPEED_MODE,
        'difficulty': CURRENT_DIFFICULTY_KEY,
    }
    try:
        with open(SETTINGS_PATH, 'w') as f:
            json.dump(payload, f)
    except Exception:
        pass


def apply_difficulty(difficulty_key):
    """Apply the chosen difficulty by updating globals for board size, reveal speed, and rules."""
    global BoardWidth, BoardHeight, XMargin, YMargin, RevealSpeed
    global CURRENT_CLICK_LIMIT, CURRENT_MATCH_MODE, CURRENT_DIFFICULTY_KEY
    global CURRENT_TIME_LIMIT, CURRENT_PREVIEW_MS, CURRENT_FOG_MISTAKE_LIMIT
    global CURRENT_COMBO_MODE, CURRENT_ENDLESS_MODE, CURRENT_DECOY_TILES

    # look up config by key
    cfg = None
    for d in DIFFICULTIES:
        if d['key'] == difficulty_key:
            cfg = d
            break
    if cfg is None:
        # fall back to normal if unknown
        for d in DIFFICULTIES:
            if d['key'] == 'normal':
                cfg = d
                break
    if cfg is None:
        return

    CURRENT_DIFFICULTY_KEY = cfg['key']
    BoardWidth = cfg['board_w']
    BoardHeight = cfg['board_h']
    base_speed = cfg['reveal_speed']
    mult = ANIM_SPEED_MULTIPLIERS.get(ANIM_SPEED_MODE, 1.0)
    RevealSpeed = max(1, int(base_speed * mult))
    XMargin = int((WindowWidth - (BoardWidth * (BoxSize + GapSize))) / 2)
    YMargin = int((WindowHeight - (BoardHeight * (BoxSize + GapSize))) / 2)
    CURRENT_CLICK_LIMIT = cfg.get('click_limit')
    CURRENT_MATCH_MODE = cfg.get('match_mode', 'both')

    # extra, optional per-mode settings
    CURRENT_TIME_LIMIT = cfg.get('time_limit')
    CURRENT_PREVIEW_MS = cfg.get('preview_ms')
    CURRENT_FOG_MISTAKE_LIMIT = cfg.get('fog_mistakes')
    CURRENT_COMBO_MODE = bool(cfg.get('combo_mode', False))
    CURRENT_ENDLESS_MODE = bool(cfg.get('endless', False))
    CURRENT_DECOY_TILES = int(cfg.get('decoy_tiles', 0) or 0)


def generateRevealedBoxesData(val): #Creates a list of lists of Boolean values
    RevealedBoxes = []
    for i in range(BoardWidth):
        RevealedBoxes.append([val] * BoardHeight)
    return RevealedBoxes


def setup_decoy_positions(board):
    """Populate DECOY_POSITIONS with full icon pairs so the board
    remains solvable. Each chosen icon contributes both of its tile
    positions as decoys, and only whole pairs are used.
    """
    global DECOY_POSITIONS
    DECOY_POSITIONS = set()
    if not CURRENT_DECOY_TILES or CURRENT_DECOY_TILES <= 0:
        return

    # Build mapping from icon -> list of coords
    positions_by_icon = {}
    for x in range(BoardWidth):
        for y in range(BoardHeight):
            icon = board[x][y]
            positions_by_icon.setdefault(icon, []).append((x, y))

    # Only icons that appear exactly twice can form a decoy pair
    pair_icons = [icon for icon, coords in positions_by_icon.items() if len(coords) == 2]
    if not pair_icons:
        return

    # Number of decoy *tiles* requested -> number of icon pairs
    requested_pairs = max(0, int(CURRENT_DECOY_TILES) // 2)
    if requested_pairs <= 0:
        return

    num_pairs = min(requested_pairs, len(pair_icons))
    chosen_icons = random.sample(pair_icons, num_pairs)

    for icon in chosen_icons:
        for pos in positions_by_icon[icon]:
            DECOY_POSITIONS.add(pos)


def getRandomizedBoard():
    """Generate a randomized board of icon pairs.

    Default behavior: classic shape+color pairs.
    Shape Match mode: many different shapes on the board,
    but matching is based on shape-only.
    """
    NumIconsUsed = int(BoardWidth * BoardHeight / 2)

    # Special layout for Shape Match mode: ensure multiple shapes appear,
    # with exactly two tiles per (shape,color) pair, while the match rule
    # in icons_match() only looks at the shape.
    if CURRENT_MATCH_MODE == 'shape':
        # Build a list of shapes to use for each pair, cycling the shape
        # list as needed for larger boards.
        shapes_for_pairs = []
        pool = list(AllShapes)
        while len(shapes_for_pairs) < NumIconsUsed:
            random.shuffle(pool)
            shapes_for_pairs.extend(pool)
        shapes_for_pairs = shapes_for_pairs[:NumIconsUsed]

        icons = []
        for shape in shapes_for_pairs:
            color = random.choice(AllColors)
            icons.append((shape, color))

        icons = icons * 2
        random.shuffle(icons)
    else:
        # Classic behavior: every shape/color combination, truncated and doubled
        icons = []
        for color in AllColors:
            for shape in AllShapes:
                icons.append((shape, color))

        random.shuffle(icons)
        icons = icons[:NumIconsUsed] * 2
        random.shuffle(icons)

    #Placing the Icons on the board
    board = []
    for x in range(BoardWidth):
        column = []
        for y in range(BoardHeight):
            column.append(icons[0])
            del icons[0]
        board.append(column)
    return board
#Main Function
def main():
    global FPSCLOCK, DISPLAYSURFACE, TIMER_FONT, GAME_START_TICKS, BEST_TIMES, CLICK_SOUND, WIN_SOUND, SPLASH_SOUND, SOUND_ENABLED
    pygame.init()
    # Try to initialize audio and load a click sound if available
    try:
        pygame.mixer.init()
        base_dir = os.path.dirname(__file__)
        click_path = os.path.join(base_dir, 'click.wav')
        win_path = os.path.join(base_dir, 'win.wav')
        splash_path = os.path.join(base_dir, 'splash.wav')
        if os.path.exists(click_path):
            CLICK_SOUND = pygame.mixer.Sound(click_path)
            CLICK_SOUND.set_volume(CLICK_VOLUME)
        if os.path.exists(win_path):
            WIN_SOUND = pygame.mixer.Sound(win_path)
            WIN_SOUND.set_volume(WIN_VOLUME)
        if os.path.exists(splash_path):
            SPLASH_SOUND = pygame.mixer.Sound(splash_path)
            SPLASH_SOUND.set_volume(SPLASH_VOLUME)
    except Exception:
        # audio failed to initialize or sound missing; continue without sound
        CLICK_SOUND = None
        WIN_SOUND = None
        SPLASH_SOUND = None

    FPSCLOCK = pygame.time.Clock()
    DISPLAYSURFACE = pygame.display.set_mode((WindowWidth, WindowHeight))
    # timer font for live display (large)
    TIMER_FONT = pygame.font.SysFont("Arial", 48)

    # Load persisted settings and then apply the chosen palette
    load_settings()
    apply_palette(CURRENT_PALETTE_KEY)

    # Load persisted best times once at startup
    load_best_times()

    def SettingsScreen():
        """Settings page for sound, palette, and animation speed."""
        global SOUND_ENABLED, CURRENT_PALETTE_KEY, ANIM_SPEED_MODE

        title_font = pygame.font.SysFont("Arial", 64)
        row_font = pygame.font.SysFont("Arial", 30)
        value_font = pygame.font.SysFont("Arial", 30)
        btn_font = pygame.font.SysFont("Arial", 32)

        palette_labels = {
            'normal': "Normal",
            'high_contrast': "High Contrast",
            'dark': "Dark",
        }
        speed_labels = {
            'normal': "Normal",
            'fast': "Fast",
            'very_fast': "Very Fast",
        }

        # focus: 0 = sound, 1 = palette, 2 = speed, 3 = back
        focused_index = 0

        # vertical layout
        first_row_y = int(WindowHeight * 0.35)
        row_spacing = 70

        while True:
            DISPLAYSURFACE.fill(LightBackGroundColor)

            title_surf = title_font.render("Settings", True, primary_text_color())
            title_rect = title_surf.get_rect(center=(WindowWidth // 2, int(WindowHeight * 0.18)))
            DISPLAYSURFACE.blit(title_surf, title_rect)

            # Row 0: Sound
            sound_y = first_row_y
            sound_label = row_font.render("Sound", True, primary_text_color())
            sound_rect = sound_label.get_rect(center=(WindowWidth // 2 - 220, sound_y))
            sound_value_str = "On" if SOUND_ENABLED else "Off"
            sound_value = value_font.render(sound_value_str, True, secondary_text_color())
            sound_value_rect = sound_value.get_rect(center=(WindowWidth // 2 + 160, sound_y))
            DISPLAYSURFACE.blit(sound_label, sound_rect)
            DISPLAYSURFACE.blit(sound_value, sound_value_rect)

            # Row 1: Palette
            palette_y = first_row_y + row_spacing
            palette_label = row_font.render("Palette", True, primary_text_color())
            palette_rect = palette_label.get_rect(center=(WindowWidth // 2 - 220, palette_y))
            palette_name = palette_labels.get(CURRENT_PALETTE_KEY, CURRENT_PALETTE_KEY)
            palette_value = value_font.render(palette_name, True, secondary_text_color())
            palette_value_rect = palette_value.get_rect(center=(WindowWidth // 2 + 160, palette_y))
            DISPLAYSURFACE.blit(palette_label, palette_rect)
            DISPLAYSURFACE.blit(palette_value, palette_value_rect)

            # Row 2: Animation Speed
            speed_y = first_row_y + row_spacing * 2
            speed_label = row_font.render("Animation", True, primary_text_color())
            speed_rect = speed_label.get_rect(center=(WindowWidth // 2 - 220, speed_y))
            speed_name = speed_labels.get(ANIM_SPEED_MODE, ANIM_SPEED_MODE)
            speed_value = value_font.render(speed_name, True, secondary_text_color())
            speed_value_rect = speed_value.get_rect(center=(WindowWidth // 2 + 160, speed_y))
            DISPLAYSURFACE.blit(speed_label, speed_rect)
            DISPLAYSURFACE.blit(speed_value, speed_value_rect)

            # Back button
            btn_w, btn_h = 220, 56
            back_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, WindowHeight - btn_h - 40, btn_w, btn_h)
            mx, my = pygame.mouse.get_pos()
            back_hover = back_rect.collidepoint((mx, my))
            back_color = (80, 120, 200) if back_hover else (60, 90, 170)
            pygame.draw.rect(DISPLAYSURFACE, back_color, back_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, back_rect, 2, border_radius=10)
            back_label = btn_font.render("Back", True, White)
            DISPLAYSURFACE.blit(back_label, back_label.get_rect(center=back_rect.center))

            # focus highlight around current row or back button
            if focused_index == 0:
                fr = pygame.Rect(sound_rect.left - 20, sound_rect.top - 10,
                                  sound_value_rect.right - sound_rect.left + 40,
                                  sound_rect.height + 20)
            elif focused_index == 1:
                fr = pygame.Rect(palette_rect.left - 20, palette_rect.top - 10,
                                  palette_value_rect.right - palette_rect.left + 40,
                                  palette_rect.height + 20)
            elif focused_index == 2:
                fr = pygame.Rect(speed_rect.left - 20, speed_rect.top - 10,
                                  speed_value_rect.right - speed_rect.left + 40,
                                  speed_rect.height + 20)
            else:
                fr = back_rect.inflate(8, 8)
            pygame.draw.rect(DISPLAYSURFACE, BoxHighlightColor, fr, 3, border_radius=10)

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYUP and event.key == K_ESCAPE:
                    return
                elif event.type == KEYDOWN:
                    if event.key in (K_UP, K_w):
                        focused_index = (focused_index - 1) % 4
                    elif event.key in (K_DOWN, K_s):
                        focused_index = (focused_index + 1) % 4
                    elif event.key in (K_LEFT, K_a):
                        # cycle values backwards for focused row
                        if focused_index == 0:
                            SOUND_ENABLED = not SOUND_ENABLED
                            save_settings()
                        elif focused_index == 1:
                            keys = list(PALETTES.keys())
                            idx = keys.index(CURRENT_PALETTE_KEY) if CURRENT_PALETTE_KEY in keys else 0
                            CURRENT_PALETTE_KEY = keys[(idx - 1) % len(keys)]
                            apply_palette(CURRENT_PALETTE_KEY)
                            save_settings()
                        elif focused_index == 2:
                            keys = list(ANIM_SPEED_MULTIPLIERS.keys())
                            idx = keys.index(ANIM_SPEED_MODE) if ANIM_SPEED_MODE in keys else 0
                            ANIM_SPEED_MODE = keys[(idx - 1) % len(keys)]
                            save_settings()
                        # focused_index == 3 (Back) does nothing
                    elif event.key in (K_RIGHT, K_d, K_RETURN, K_SPACE):
                        if focused_index == 0:
                            SOUND_ENABLED = not SOUND_ENABLED
                            save_settings()
                        elif focused_index == 1:
                            keys = list(PALETTES.keys())
                            idx = keys.index(CURRENT_PALETTE_KEY) if CURRENT_PALETTE_KEY in keys else 0
                            CURRENT_PALETTE_KEY = keys[(idx + 1) % len(keys)]
                            apply_palette(CURRENT_PALETTE_KEY)
                            save_settings()
                        elif focused_index == 2:
                            keys = list(ANIM_SPEED_MULTIPLIERS.keys())
                            idx = keys.index(ANIM_SPEED_MODE) if ANIM_SPEED_MODE in keys else 0
                            ANIM_SPEED_MODE = keys[(idx + 1) % len(keys)]
                            save_settings()
                        else:
                            return
                elif event.type == MOUSEBUTTONUP and event.button == 1:
                    if back_rect.collidepoint(event.pos):
                        return
                    # click on rows to toggle/cycle
                    if sound_rect.collidepoint(event.pos) or sound_value_rect.collidepoint(event.pos):
                        SOUND_ENABLED = not SOUND_ENABLED
                        save_settings()
                    elif palette_rect.collidepoint(event.pos) or palette_value_rect.collidepoint(event.pos):
                        keys = list(PALETTES.keys())
                        idx = keys.index(CURRENT_PALETTE_KEY) if CURRENT_PALETTE_KEY in keys else 0
                        CURRENT_PALETTE_KEY = keys[(idx + 1) % len(keys)]
                        apply_palette(CURRENT_PALETTE_KEY)
                        save_settings()
                    elif speed_rect.collidepoint(event.pos) or speed_value_rect.collidepoint(event.pos):
                        keys = list(ANIM_SPEED_MULTIPLIERS.keys())
                        idx = keys.index(ANIM_SPEED_MODE) if ANIM_SPEED_MODE in keys else 0
                        ANIM_SPEED_MODE = keys[(idx + 1) % len(keys)]
                        save_settings()

            pygame.display.update()
            FPSCLOCK.tick(FPS)

    def SplashScreen():
        """Show a short splash screen on first startup."""
        title_font = pygame.font.SysFont("Arial", 52)
        sub_font = pygame.font.SysFont("Arial", 26)

        start_ticks = pygame.time.get_ticks()
        duration_ms = 5000  # auto-advance after ~5 seconds

        # Play a one-time splash sound when the screen appears (if available).
        played_sound = False

        while True:
            DISPLAYSURFACE.fill(LightBackGroundColor)

            title_surf = title_font.render("Wheria: The Memory Puzzle Game", True, primary_text_color())
            sub_surf = sub_font.render("Developed by amak25", True, secondary_text_color())
            title_rect = title_surf.get_rect(center=(WindowWidth // 2, WindowHeight // 2 - 20))
            sub_rect = sub_surf.get_rect(center=(WindowWidth // 2, WindowHeight // 2 + 30))

            DISPLAYSURFACE.blit(title_surf, title_rect)
            DISPLAYSURFACE.blit(sub_surf, sub_rect)

            if not played_sound:
                try:
                    if SOUND_ENABLED:
                        if 'SPLASH_SOUND' in globals() and SPLASH_SOUND:
                            SPLASH_SOUND.play()
                        elif WIN_SOUND:
                            WIN_SOUND.play()
                except Exception:
                    pass
                played_sound = True

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type in (KEYUP, MOUSEBUTTONUP):
                    return

            # auto-dismiss after duration
            if pygame.time.get_ticks() - start_ticks >= duration_ms:
                return

            pygame.display.update()
            FPSCLOCK.tick(FPS)

    def ModesInfoScreen():
        """Show a simple screen that explains each game mode and its rules."""
        title_font = pygame.font.SysFont("Arial", 64)
        text_font = pygame.font.SysFont("Arial", 26)
        btn_font = pygame.font.SysFont("Arial", 32)

        # Pre-written descriptions to keep layout simple and readable
        lines = [
            "Normal: 4x4 board. Match shape + color. Unlimited flips.",
            "Big Grid: 6x6 board. More tiles to remember.",
            "Limited Clicks: 4x4 board. You lose when clicks run out.",
            "Shape Match: Only shape must match, colors can differ.",
            "Timed Sprint: Clear a 4x4 board before the timer expires.",
            "Daily Challenge: Same seeded 4x4 puzzle for everyone each day.",
            "Endless Marathon: Finish a board to instantly get a new one.",
            "Memory Preview: See the full board briefly at the start.",
            "Fog of War: Lose the run after several mismatches.",
            "Combo Chain: Consecutive matches build up a combo streak.",
            "Decoy Tiles: Some tiles are decoys and never need to be matched.",
        ]

        # Vertical layout for rules list: fixed top and spacing for clearer balance
        row_spacing = 34  # pixels between rule lines
        first_row_y = 200

        while True:
            DISPLAYSURFACE.fill(LightBackGroundColor)

            title_surf = title_font.render("Game Modes & Rules", True, primary_text_color())
            title_rect = title_surf.get_rect(center=(WindowWidth // 2, 90))
            DISPLAYSURFACE.blit(title_surf, title_rect)

            # Draw description lines
            y = first_row_y
            for text in lines:
                s = text_font.render(text, True, secondary_text_color())
                r = s.get_rect(center=(WindowWidth // 2, y))
                DISPLAYSURFACE.blit(s, r)
                y += row_spacing

            # Keyboard shortcuts section
            controls_title_font = pygame.font.SysFont("Arial", 30)
            controls_title = controls_title_font.render("Keyboard Shortcuts", True, primary_text_color())
            controls_title_y = y + int(WindowHeight * 0.04)
            DISPLAYSURFACE.blit(controls_title, controls_title.get_rect(center=(WindowWidth // 2, controls_title_y)))

            controls = [
                "Menus: Up/Down or W/S to move between buttons.",
                "Menus: Left/Right or A/D to change the selected mode.",
                "Menus: Enter or Space to activate the focused button.",
                "In-game: Arrow keys or WASD move the tile cursor.",
                "In-game: Enter or Space flip the selected tile.",
                "In-game: Q returns to the main menu; Esc closes the game.",
            ]
            cy = controls_title_y + 36
            for line in controls:
                s = text_font.render(line, True, secondary_text_color())
                r = s.get_rect(center=(WindowWidth // 2, cy))
                DISPLAYSURFACE.blit(s, r)
                cy += 28

            # Back button
            btn_w, btn_h = 220, 56
            back_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, WindowHeight - btn_h - 40, btn_w, btn_h)
            mx, my = pygame.mouse.get_pos()
            back_hover = back_rect.collidepoint((mx, my))
            back_color = (80, 120, 200) if back_hover else (60, 90, 170)
            pygame.draw.rect(DISPLAYSURFACE, back_color, back_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, back_rect, 2, border_radius=10)
            back_label = btn_font.render("Back", True, White)
            DISPLAYSURFACE.blit(back_label, back_label.get_rect(center=back_rect.center))

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYUP and event.key == K_ESCAPE:
                    # Return to Start screen
                    return
                elif event.type == MOUSEBUTTONUP and event.button == 1:
                    if back_rect.collidepoint(event.pos):
                        return

            pygame.display.update()
            FPSCLOCK.tick(FPS)

    def BestTimesScreen():
        """Show a simple page listing best clear times per mode."""
        global BEST_TIMES
        title_font = pygame.font.SysFont("Arial", 64)
        row_font = pygame.font.SysFont("Arial", 28)
        btn_font = pygame.font.SysFont("Arial", 32)

        # Build rows from DIFFICULTIES order
        rows = []
        for d in DIFFICULTIES:
            key = d['key']
            label = d['label']
            best = BEST_TIMES.get(key)
            if best is None:
                best_str = "--"
            else:
                best_str = format_time(best)
            rows.append((label, best_str))

        # Compute vertical layout so the table is centered nicely
        row_count = len(rows)
        row_spacing = int(WindowHeight * 0.05)  # about 5% of height between rows
        table_height = (row_count - 1) * row_spacing if row_count > 0 else 0
        first_row_y = WindowHeight // 2 - table_height // 2

        while True:
            DISPLAYSURFACE.fill(LightBackGroundColor)

            title_surf = title_font.render("Best Times", True, primary_text_color())
            title_rect = title_surf.get_rect(center=(WindowWidth // 2, 80))
            DISPLAYSURFACE.blit(title_surf, title_rect)

            # Column headers
            header_mode = row_font.render("Mode", True, secondary_text_color())
            header_time = row_font.render("Best Time", True, secondary_text_color())
            col_mode_x = WindowWidth // 2 - 260
            col_time_x = WindowWidth // 2 + 180
            header_y = first_row_y - 40
            DISPLAYSURFACE.blit(header_mode, header_mode.get_rect(center=(col_mode_x, header_y)))
            DISPLAYSURFACE.blit(header_time, header_time.get_rect(center=(col_time_x, header_y)))

            # Draw each row
            y = first_row_y
            for label, best_str in rows:
                mode_surf = row_font.render(label, True, primary_text_color())
                time_surf = row_font.render(best_str, True, primary_text_color())
                DISPLAYSURFACE.blit(mode_surf, mode_surf.get_rect(center=(col_mode_x, y)))
                DISPLAYSURFACE.blit(time_surf, time_surf.get_rect(center=(col_time_x, y)))
                y += row_spacing

            # Back button
            btn_w, btn_h = 220, 56
            back_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, WindowHeight - btn_h - 40, btn_w, btn_h)
            mx, my = pygame.mouse.get_pos()
            back_hover = back_rect.collidepoint((mx, my))
            back_color = (80, 120, 200) if back_hover else (60, 90, 170)
            pygame.draw.rect(DISPLAYSURFACE, back_color, back_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, back_rect, 2, border_radius=10)
            back_label = btn_font.render("Back", True, White)
            DISPLAYSURFACE.blit(back_label, back_label.get_rect(center=back_rect.center))

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYUP and event.key == K_ESCAPE:
                    return
                elif event.type == MOUSEBUTTONUP and event.button == 1:
                    if back_rect.collidepoint(event.pos):
                        return

            pygame.display.update()
            FPSCLOCK.tick(FPS)

    def StartScreen():
        """Show a start page with Start/Exit and difficulty selection.

        Returns (difficulty_key, start_snapshot_surface).
        """
        global CURRENT_DIFFICULTY_KEY
        title_font = pygame.font.SysFont("Arial", 72)
        btn_font = pygame.font.SysFont("Arial", 36)
        mode_font = pygame.font.SysFont("Arial", 28)

        # start from current difficulty if available
        current_index = 0
        for i, d in enumerate(DIFFICULTIES):
            if d['key'] == CURRENT_DIFFICULTY_KEY:
                current_index = i
                break

        # keyboard focus among main buttons:
        # 0 = Start, 1 = Modes & Rules, 2 = Best Times, 3 = Exit
        focused_index = 0

        while True:
            DISPLAYSURFACE.fill(LightBackGroundColor)

            # Fonts for subtitle and instructions
            subtitle_font = pygame.font.SysFont("Arial", 28)
            instr_font = pygame.font.SysFont("Arial", 24)

            title = title_font.render("WHERIA", True, primary_text_color())
            subtitle_surf = subtitle_font.render("The Memory Puzzle Game", True, secondary_text_color())
            instr = instr_font.render("Choose a mode, then start when you're ready.", True, secondary_text_color())

            # Evenly spaced vertical layout (fractions of window height)
            title_y = int(WindowHeight * 0.20)
            subtitle_y = int(WindowHeight * 0.27)
            instr_y = int(WindowHeight * 0.34)
            start_center_y = int(WindowHeight * 0.45)
            exit_center_y = int(WindowHeight * 0.54)
            mode_center_y = int(WindowHeight * 0.63)
            info_center_y = int(WindowHeight * 0.72)
            settings_center_y = int(WindowHeight * 0.81)
            records_center_y = int(WindowHeight * 0.90)

            btn_w, btn_h = 300, 64
            start_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, start_center_y - btn_h // 2, btn_w, btn_h)
            exit_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, exit_center_y - btn_h // 2, btn_w, btn_h)
            info_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, info_center_y - btn_h // 2, btn_w, btn_h)
            settings_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, settings_center_y - btn_h // 2, btn_w, btn_h)
            records_rect = pygame.Rect(WindowWidth // 2 - btn_w // 2, records_center_y - btn_h // 2, btn_w, btn_h)

            # difficulty selector centered between buttons and info
            mode_label = f"Mode: {DIFFICULTIES[current_index]['label']}"
            mode_surf = mode_font.render(mode_label, True, primary_text_color())
            mode_rect = mode_surf.get_rect(center=(WindowWidth // 2, mode_center_y))
            arrow_size = 40
            left_arrow_rect = pygame.Rect(mode_rect.left - arrow_size - 10, mode_rect.centery - arrow_size // 2, arrow_size, arrow_size)
            right_arrow_rect = pygame.Rect(mode_rect.right + 10, mode_rect.centery - arrow_size // 2, arrow_size, arrow_size)

            mx, my = pygame.mouse.get_pos()
            start_hover = start_rect.collidepoint((mx, my))
            exit_hover = exit_rect.collidepoint((mx, my))
            info_hover = info_rect.collidepoint((mx, my))
            settings_hover = settings_rect.collidepoint((mx, my))
            records_hover = records_rect.collidepoint((mx, my))
            left_hover = left_arrow_rect.collidepoint((mx, my))
            right_hover = right_arrow_rect.collidepoint((mx, my))

            start_color = (100, 200, 100) if start_hover else (40, 180, 40)
            exit_color = (220, 60, 60) if exit_hover else (180, 40, 40)
            info_color = (80, 120, 200) if info_hover else (60, 90, 170)
            settings_color = (120, 180, 120) if settings_hover else (80, 140, 90)
            records_color = (80, 180, 240) if records_hover else (40, 140, 200)
            arrow_color = (80, 80, 80)
            arrow_hover_color = (40, 40, 40)

            pygame.draw.rect(DISPLAYSURFACE, start_color, start_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, exit_color, exit_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, info_color, info_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, settings_color, settings_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, records_color, records_rect, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, start_rect, 2, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, exit_rect, 2, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, info_rect, 2, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, settings_rect, 2, border_radius=10)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, records_rect, 2, border_radius=10)

            # arrows
            pygame.draw.rect(DISPLAYSURFACE, arrow_hover_color if left_hover else arrow_color, left_arrow_rect, border_radius=8)
            pygame.draw.rect(DISPLAYSURFACE, arrow_hover_color if right_hover else arrow_color, right_arrow_rect, border_radius=8)
            # arrow labels
            left_label = mode_font.render("<", True, White)
            right_label = mode_font.render(">", True, White)

            # title, subtitle & instructions at the top
            DISPLAYSURFACE.blit(title, title.get_rect(center=(WindowWidth // 2, title_y)))
            DISPLAYSURFACE.blit(subtitle_surf, subtitle_surf.get_rect(center=(WindowWidth // 2, subtitle_y)))
            DISPLAYSURFACE.blit(instr, instr.get_rect(center=(WindowWidth // 2, instr_y)))

            start_label = btn_font.render("Start Game", True, White)
            exit_label = btn_font.render("Exit Game", True, White)
            info_label = btn_font.render("Modes & Rules", True, White)
            settings_label = btn_font.render("Settings", True, White)
            records_label = btn_font.render("Best Times", True, White)
            DISPLAYSURFACE.blit(start_label, start_label.get_rect(center=start_rect.center))
            DISPLAYSURFACE.blit(exit_label, exit_label.get_rect(center=exit_rect.center))
            DISPLAYSURFACE.blit(info_label, info_label.get_rect(center=info_rect.center))
            DISPLAYSURFACE.blit(settings_label, settings_label.get_rect(center=settings_rect.center))
            DISPLAYSURFACE.blit(records_label, records_label.get_rect(center=records_rect.center))

            # difficulty label and arrows (inside a pill-shaped background)
            mode_bg = mode_rect.inflate(40, 16)
            # Use a palette-aware background so the mode text
            # has good contrast in dark and high-contrast themes.
            if CURRENT_PALETTE_KEY == 'dark':
                mode_bg_color = LightBackGroundColor
            else:
                mode_bg_color = (250, 239, 210)
            pygame.draw.rect(DISPLAYSURFACE, mode_bg_color, mode_bg, border_radius=18)
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, mode_bg, 2, border_radius=18)
            DISPLAYSURFACE.blit(mode_surf, mode_rect)
            DISPLAYSURFACE.blit(left_label, left_label.get_rect(center=left_arrow_rect.center))
            DISPLAYSURFACE.blit(right_label, right_label.get_rect(center=right_arrow_rect.center))

            # keyboard focus highlight around the active button
            focus_rects = [start_rect, info_rect, settings_rect, records_rect, exit_rect]
            if 0 <= focused_index < len(focus_rects):
                fr = focus_rects[focused_index].inflate(8, 8)
                pygame.draw.rect(DISPLAYSURFACE, BoxHighlightColor, fr, 3, border_radius=12)

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYUP and event.key == K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYDOWN:
                    # Arrow/WASD to move focus; left/right to change mode.
                    if event.key in (K_UP, K_w):
                        focused_index = (focused_index - 1) % len(focus_rects)
                    elif event.key in (K_DOWN, K_s):
                        focused_index = (focused_index + 1) % len(focus_rects)
                    elif event.key in (K_LEFT, K_a):
                        current_index = (current_index - 1) % len(DIFFICULTIES)
                    elif event.key in (K_RIGHT, K_d):
                        current_index = (current_index + 1) % len(DIFFICULTIES)
                    elif event.key in (K_RETURN, K_SPACE):
                        # Activate the focused button
                        if focused_index == 0:
                            try:
                                if SOUND_ENABLED and CLICK_SOUND:
                                    CLICK_SOUND.play()
                            except Exception:
                                pass
                            start_snapshot = DISPLAYSURFACE.copy()
                            pygame.time.wait(120)
                            chosen_key = DIFFICULTIES[current_index]['key']
                            # Persist the chosen difficulty
                            CURRENT_DIFFICULTY_KEY = chosen_key
                            save_settings()
                            return chosen_key, start_snapshot
                        elif focused_index == 1:
                            try:
                                if SOUND_ENABLED and CLICK_SOUND:
                                    CLICK_SOUND.play()
                            except Exception:
                                pass
                            ModesInfoScreen()
                        elif focused_index == 2:
                            try:
                                if SOUND_ENABLED and CLICK_SOUND:
                                    CLICK_SOUND.play()
                            except Exception:
                                pass
                            SettingsScreen()
                        elif focused_index == 3:
                            try:
                                if SOUND_ENABLED and CLICK_SOUND:
                                    CLICK_SOUND.play()
                            except Exception:
                                pass
                            BestTimesScreen()
                        elif focused_index == 4:
                            try:
                                if SOUND_ENABLED and CLICK_SOUND:
                                    CLICK_SOUND.play()
                            except Exception:
                                pass
                            pygame.quit()
                            sys.exit()
                elif event.type == MOUSEBUTTONUP and event.button == 1:
                    if left_arrow_rect.collidepoint(event.pos):
                        current_index = (current_index - 1) % len(DIFFICULTIES)
                    elif right_arrow_rect.collidepoint(event.pos):
                        current_index = (current_index + 1) % len(DIFFICULTIES)
                    elif start_rect.collidepoint(event.pos):
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        # capture the start screen as a surface so we can crossfade
                        start_snapshot = DISPLAYSURFACE.copy()
                        pygame.time.wait(120)
                        chosen_key = DIFFICULTIES[current_index]['key']
                        CURRENT_DIFFICULTY_KEY = chosen_key
                        save_settings()
                        return chosen_key, start_snapshot
                    elif info_rect.collidepoint(event.pos):
                        # Show the modes / rules screen, then return here
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        ModesInfoScreen()
                    elif settings_rect.collidepoint(event.pos):
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        SettingsScreen()
                    elif records_rect.collidepoint(event.pos):
                        # Show best times / records screen
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        BestTimesScreen()
                    elif exit_rect.collidepoint(event.pos):
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        pygame.quit()
                        sys.exit()

            pygame.display.update()
            FPSCLOCK.tick(FPS)
    # Show splash once before entering the main menu loop.
    SplashScreen()

    # After the StartScreen helper, run the main gameplay loop.
    # This loop shows the Start screen, then initializes a board and
    # runs an interactive game session until the player quits to Start
    # or finishes a game and selects Play Again / Start.
    small_font = pygame.font.SysFont("Arial", 20)
    while True:
        # Wait on the start screen until user hits Start or Exit
        # StartScreen now returns (difficulty_key, snapshot surface) for crossfade.
        difficulty_key, start_snapshot = StartScreen()

        # Apply difficulty for this game session
        apply_difficulty(difficulty_key)

        # For Daily Challenge, seed the RNG from today's date so the
        # board layout is consistent for all players on that day.
        if difficulty_key == 'daily':
            today = datetime.date.today()
            random.seed(today.toordinal())

        # Initialize a new game
        MainBoard = getRandomizedBoard()
        RevealedBoxes = generateRevealedBoxesData(False)

        # Set up decoy tiles for modes that use them (using full icon pairs)
        setup_decoy_positions(MainBoard)
        # Prepare the gameplay snapshot to crossfade into
        DISPLAYSURFACE.fill(BackgroundColor)
        DrawBoard(MainBoard, RevealedBoxes)
        pygame.display.update()
        game_snapshot = DISPLAYSURFACE.copy()

        # Crossfade from the start screen snapshot into the gameplay snapshot
        try:
            CrossfadeSurfaces(start_snapshot, game_snapshot, duration_ms=1000)
        except Exception:
            # if anything goes wrong with crossfade, fall back to immediate transition
            pass

        # Optional full-board preview before the normal start animation
        if CURRENT_PREVIEW_MS:
            preview_revealed = generateRevealedBoxesData(True)
            DISPLAYSURFACE.fill(BackgroundColor)
            DrawBoard(MainBoard, preview_revealed)
            pygame.display.update()
            pygame.time.wait(int(CURRENT_PREVIEW_MS))
            RevealedBoxes = generateRevealedBoxesData(False)

        StartGameAnimation(MainBoard)
        GAME_START_TICKS = pygame.time.get_ticks()

        firstSelection = None
        in_game = True
        clicks_used = 0
        mismatch_count = 0
        boards_cleared = 0
        endless_total_time = 0.0
        combo_count = 0
        best_combo = 0
        # keyboard-controlled selection cursor for gameplay
        cursor_x = 0
        cursor_y = 0
        while in_game:
            DISPLAYSURFACE.fill(BackgroundColor)
            DrawBoard(MainBoard, RevealedBoxes)

            # keyboard focus highlight on the selected tile
            try:
                if 0 <= cursor_x < BoardWidth and 0 <= cursor_y < BoardHeight:
                    DrawHighlightBox(cursor_x, cursor_y)
            except Exception:
                pass

            # In-game Quit button (top-right) -> returns to StartScreen
            quit_btn_w, quit_btn_h = 110, 40
            quit_rect = pygame.Rect(WindowWidth - quit_btn_w - 12, 12, quit_btn_w, quit_btn_h)
            pygame.draw.rect(DISPLAYSURFACE, (220, 60, 60), quit_rect, border_radius=8)
            qlabel = small_font.render("Quit", True, White)
            DISPLAYSURFACE.blit(qlabel, qlabel.get_rect(center=quit_rect.center))

            # timer overlay
            try:
                draw_timer_overlay()
            except Exception:
                pass
            # clicks overlay for limited-click mode
            try:
                draw_clicks_overlay(clicks_used, CURRENT_CLICK_LIMIT)
            except Exception:
                pass

            # endless mode overlay (how many boards cleared so far)
            if CURRENT_ENDLESS_MODE and boards_cleared > 0:
                try:
                    draw_endless_overlay(boards_cleared)
                except Exception:
                    pass

            # combo chain overlay
            if CURRENT_COMBO_MODE and combo_count >= 2:
                try:
                    draw_combo_overlay(combo_count)
                except Exception:
                    pass

            # Timed Sprint: check for time limit expiry
            if CURRENT_TIME_LIMIT is not None and GAME_START_TICKS is not None:
                elapsed = (pygame.time.get_ticks() - GAME_START_TICKS) / 1000.0
                if elapsed >= CURRENT_TIME_LIMIT and not HasWon(RevealedBoxes):
                    ShowTimeUpOverlay(CURRENT_TIME_LIMIT)
                    GAME_START_TICKS = None
                    in_game = False
                    pygame.display.update()
                    break

            for event in pygame.event.get():
                if event.type == QUIT:
                    pygame.quit()
                    sys.exit()
                elif event.type == KEYDOWN:
                    # Move tile cursor with arrows or WASD
                    if event.key in (K_LEFT, K_a):
                        cursor_x = max(0, cursor_x - 1)
                    elif event.key in (K_RIGHT, K_d):
                        cursor_x = min(BoardWidth - 1, cursor_x + 1)
                    elif event.key in (K_UP, K_w):
                        cursor_y = max(0, cursor_y - 1)
                    elif event.key in (K_DOWN, K_s):
                        cursor_y = min(BoardHeight - 1, cursor_y + 1)
                elif event.type == KEYUP:
                    if event.key == K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    elif event.key == K_q:
                        # keyboard quit back to Start screen
                        GAME_START_TICKS = None
                        in_game = False
                        break
                    elif event.key in (K_RETURN, K_SPACE):
                        # Simulate a mouse click on the focused tile so
                        # keyboard and mouse share identical match logic.
                        BoxX, BoxY = cursor_x, cursor_y
                        if 0 <= BoxX < BoardWidth and 0 <= BoxY < BoardHeight:
                            left, top = LeftTopCoordsOfBox(BoxX, BoxY)
                            click_pos = (left + BoxSize // 2, top + BoxSize // 2)
                            fake_event = pygame.event.Event(MOUSEBUTTONUP, {
                                'button': 1,
                                'pos': click_pos,
                            })
                            pygame.event.post(fake_event)
                elif event.type == MOUSEBUTTONUP and event.button == 1:
                    if quit_rect.collidepoint(event.pos):
                        # return to Start screen; stop timer
                        GAME_START_TICKS = None
                        in_game = False
                        break

                    mousex, mousey = event.pos
                    BoxX, BoxY = GetBoxAtPixel(mousex, mousey)
                    if BoxX is not None and not RevealedBoxes[BoxX][BoxY] and (BoxX, BoxY) not in DECOY_POSITIONS:
                        # reveal clicked box
                        RevealBoxesAnimation(MainBoard, [(BoxX, BoxY)])
                        RevealedBoxes[BoxX][BoxY] = True
                        clicks_used += 1
                        # check click limit (only meaningful for limited-click difficulty)
                        if CURRENT_CLICK_LIMIT is not None and clicks_used >= CURRENT_CLICK_LIMIT and not HasWon(RevealedBoxes):
                            ShowOutOfClicksOverlay(clicks_used, CURRENT_CLICK_LIMIT)
                            GAME_START_TICKS = None
                            in_game = False
                            break
                        if firstSelection is None:
                            firstSelection = (BoxX, BoxY)
                        else:
                            icon1shape, icon1color = GetShapeAndColor(MainBoard, firstSelection[0], firstSelection[1])
                            icon2shape, icon2color = GetShapeAndColor(MainBoard, BoxX, BoxY)
                            if not icons_match(icon1shape, icon1color, icon2shape, icon2color):
                                # short pause and cover back
                                snapshot = DISPLAYSURFACE.copy()
                                pause_start = pygame.time.get_ticks()
                                pause_ms = 500
                                while pygame.time.get_ticks() - pause_start < pause_ms:
                                    DISPLAYSURFACE.blit(snapshot, (0, 0))
                                    try:
                                        draw_timer_overlay()
                                    except Exception:
                                        pass
                                    pygame.display.update()
                                    FPSCLOCK.tick(FPS)
                                CoverBoxesAnimation(MainBoard, [firstSelection])
                                CoverBoxesAnimation(MainBoard, [(BoxX, BoxY)])
                                RevealedBoxes[firstSelection[0]][firstSelection[1]] = False
                                RevealedBoxes[BoxX][BoxY] = False
                                # reset combo streak in Combo Chain mode
                                if CURRENT_COMBO_MODE:
                                    combo_count = 0

                                # Fog of War: lose after too many mismatches
                                if CURRENT_FOG_MISTAKE_LIMIT is not None and not HasWon(RevealedBoxes):
                                    mismatch_count += 1
                                    if mismatch_count >= CURRENT_FOG_MISTAKE_LIMIT:
                                        ShowFogOverlay(mismatch_count, CURRENT_FOG_MISTAKE_LIMIT)
                                        GAME_START_TICKS = None
                                        in_game = False
                                        break
                            else:
                                # successful match
                                if CURRENT_COMBO_MODE:
                                    combo_count += 1
                                    if combo_count > best_combo:
                                        best_combo = combo_count

                                if HasWon(RevealedBoxes):
                                    elapsed_seconds = (pygame.time.get_ticks() - GAME_START_TICKS) / 1000.0 if GAME_START_TICKS else 0
                                    try:
                                        if SOUND_ENABLED and WIN_SOUND:
                                            WIN_SOUND.play()
                                    except Exception:
                                        pass
                                    GameWonAnimation(MainBoard)

                                    if CURRENT_ENDLESS_MODE:
                                        boards_cleared += 1
                                        endless_total_time += elapsed_seconds
                                        # immediately start a new board; keep playing
                                        MainBoard = getRandomizedBoard()
                                        RevealedBoxes = generateRevealedBoxesData(False)
                                        # reset any per-board state
                                        firstSelection = None
                                        clicks_used = 0
                                        mismatch_count = 0
                                        combo_count = 0
                                        # regenerate decoys if the current difficulty uses them
                                        setup_decoy_positions(MainBoard)
                                        StartGameAnimation(MainBoard)
                                        GAME_START_TICKS = pygame.time.get_ticks()
                                        cursor_x, cursor_y = 0, 0
                                    else:
                                        # Build per-run stats for the post-game screen
                                        stats = {
                                            'mode_key': CURRENT_DIFFICULTY_KEY,
                                            'clicks_used': clicks_used,
                                            'click_limit': CURRENT_CLICK_LIMIT,
                                            'mismatches': mismatch_count,
                                            'fog_limit': CURRENT_FOG_MISTAKE_LIMIT,
                                            'time_limit': CURRENT_TIME_LIMIT,
                                            'combo_best': best_combo,
                                            'decoys': len(DECOY_POSITIONS),
                                        }
                                        action = PostGameScreen(MainBoard, elapsed_seconds, stats, CURRENT_DIFFICULTY_KEY)
                                        GAME_START_TICKS = None
                                        if action == 'start':
                                            in_game = False
                                            break
                                        # play again: reinitialize board and restart inner loop
                                        MainBoard = getRandomizedBoard()
                                        RevealedBoxes = generateRevealedBoxesData(False)
                                        StartGameAnimation(MainBoard)
                                        GAME_START_TICKS = pygame.time.get_ticks()
                                        firstSelection = None
                                        cursor_x, cursor_y = 0, 0
                            firstSelection = None

            pygame.display.update()
            FPSCLOCK.tick(FPS)

        # If the player was in Endless Marathon and cleared at least
        # one board before quitting, show a simple summary screen.
        if CURRENT_ENDLESS_MODE and boards_cleared > 0:
            EndlessSummaryScreen(boards_cleared, endless_total_time, best_combo)
    

# Revealing and Covering Animations
def RevealBoxesAnimation(board, BoxesToReveal):
    # Do the 'box reveal" animation
    for coverage in range(BoxSize, (-RevealSpeed) - 1, -(RevealSpeed)):
        DrawBoxCovers(board, BoxesToReveal, coverage)

def CoverBoxesAnimation(board, BoxesToCover):
    # Do the "box cover" animation
    for coverage in range(0, BoxSize + RevealSpeed, RevealSpeed): 
        DrawBoxCovers(board, BoxesToCover, coverage)
        
# Utility helpers (coordinates, grouping, hit tests, icon drawing)
def SplitIntoGroupsOf(GroupSize, TheList):
    result = []
    for i in range(0, len(TheList), GroupSize):
        result.append(TheList[i:i + GroupSize])
    return result


def LeftTopCoordsOfBox(BoxX, BoxY):
    left = BoxX * (BoxSize + GapSize) + XMargin
    top = BoxY * (BoxSize + GapSize) + YMargin
    return (left, top)


def GetBoxAtPixel(x, y):
    for BoxX in range(BoardWidth):
        for BoxY in range(BoardHeight):
            left, top = LeftTopCoordsOfBox(BoxX, BoxY)
            BoxRect = pygame.Rect(left, top, BoxSize, BoxSize)
            if BoxRect.collidepoint(x, y):
                return (BoxX, BoxY)
    return (None, None)


def DrawIcon(shape, color, BoxX, BoxY):
    quarter = int(BoxSize * 0.25)
    half = int(BoxSize * 0.5)
    left, top = LeftTopCoordsOfBox(BoxX, BoxY)
    render_color = color
    if shape == Donut:
        pygame.draw.circle(DISPLAYSURFACE, render_color, (left + half, top + half), half - 5)
        pygame.draw.circle(DISPLAYSURFACE, BackgroundColor, (left + half, top + half), quarter - 5)
    elif shape == Square:
        pygame.draw.rect(DISPLAYSURFACE, render_color, (left + quarter, top + quarter, BoxSize - half, BoxSize - half))
    elif shape == Diamond:
        pygame.draw.polygon(DISPLAYSURFACE, render_color, ((left + half, top), (left + BoxSize - 1, top + half), (left + half, top + BoxSize - 1), (left, top + half)))
    elif shape == Lines:
        for i in range(0, BoxSize, 4):
            pygame.draw.line(DISPLAYSURFACE, render_color, (left, top + i), (left + i, top))
            pygame.draw.line(DISPLAYSURFACE, render_color, (left + i, top + BoxSize - 1), (left + BoxSize - 1, top + i))
    elif shape == Oval:
        pygame.draw.ellipse(DISPLAYSURFACE, render_color, (left + 1, top + quarter, BoxSize - 2, half))
    elif shape == Star:
        # five-pointed star centered in the box
        cx, cy = left + half, top + half
        outer_r = half - 4
        inner_r = int(outer_r * 0.5)
        points = []
        for i in range(10):
            angle = i * math.pi / 5.0 - math.pi / 2.0
            r = outer_r if i % 2 == 0 else inner_r
            px = cx + int(r * math.cos(angle))
            py = cy + int(r * math.sin(angle))
            points.append((px, py))
        pygame.draw.polygon(DISPLAYSURFACE, render_color, points)
    elif shape == Triangle:
        # upright triangle
        pygame.draw.polygon(DISPLAYSURFACE, render_color, (
            (left + half, top + 4),
            (left + 4, top + BoxSize - 4),
            (left + BoxSize - 4, top + BoxSize - 4),
        ))
    elif shape == Hexagon:
        # regular hexagon shape
        cx, cy = left + half, top + half
        radius = half - 6
        points = []
        for i in range(6):
            angle = math.radians(60 * i - 30)  # flat-top hexagon
            px = cx + int(radius * math.cos(angle))
            py = cy + int(radius * math.sin(angle))
            points.append((px, py))
        pygame.draw.polygon(DISPLAYSURFACE, render_color, points)
    elif shape == Cross:
        # plus-shaped cross using two rectangles
        thickness = int(BoxSize * 0.2)
        # vertical bar
        vx = left + half - thickness // 2
        vy = top + 4
        pygame.draw.rect(DISPLAYSURFACE, render_color, (vx, vy, thickness, BoxSize - 8))
        # horizontal bar
        hx = left + 4
        hy = top + half - thickness // 2
        pygame.draw.rect(DISPLAYSURFACE, render_color, (hx, hy, BoxSize - 8, thickness))


def GetShapeAndColor(board, BoxX, BoxY):
    return board[BoxX][BoxY][0], board[BoxX][BoxY][1]


def icons_match(shape1, color1, shape2, color2):
    """Return True if two icons match according to the current match mode."""
    if CURRENT_MATCH_MODE == 'shape':
        return shape1 == shape2
    # default: both shape and color must match
    return shape1 == shape2 and color1 == color2


def DrawBoxCovers(board, boxes, coverage):
    for Box in boxes:
        left, top = LeftTopCoordsOfBox(Box[0], Box[1])
        pygame.draw.rect(DISPLAYSURFACE, BackgroundColor, (left, top, BoxSize, BoxSize))
        shape, color = GetShapeAndColor(board, Box[0], Box[1])
        DrawIcon(shape, color, Box[0], Box[1])
        if coverage > 0:
            pygame.draw.rect(DISPLAYSURFACE, BoxColor, (left, top, coverage, BoxSize))
    try:
        draw_timer_overlay()
    except Exception:
        pass
    pygame.display.update()
    FPSCLOCK.tick(FPS)


def CrossfadeSurfaces(from_surf, to_surf, duration_ms=1000):
    """Crossfade from `from_surf` to `to_surf` over `duration_ms` milliseconds.
    Both surfaces must be the same size as the display.
    """
    if from_surf is None or to_surf is None:
        return
    start = pygame.time.get_ticks()
    end = start + duration_ms
    while True:
        now = pygame.time.get_ticks()
        if now >= end:
            # final frame: draw the target surface
            DISPLAYSURFACE.blit(to_surf, (0, 0))
            pygame.display.update()
            FPSCLOCK.tick(FPS)
            break
        frac = (now - start) / float(duration_ms)
        # apply sinusoidal ease-in/out for a smoother, more natural transition
        eased_frac = (1 - math.cos(math.pi * frac)) / 2.0
        alpha = int(255 * eased_frac)
        # draw from surface then overlay the to_surf with eased alpha
        DISPLAYSURFACE.blit(from_surf, (0, 0))
        temp = to_surf.copy()
        temp.set_alpha(alpha)
        DISPLAYSURFACE.blit(temp, (0, 0))
        pygame.display.update()
        FPSCLOCK.tick(FPS)

#Drawing Entire Board
def DrawBoard(board, revealed):
    #Draws all of the boxes in their covered or revealed state
    for BoxX in range(BoardWidth):
        for BoxY in range(BoardHeight):
            left, top = LeftTopCoordsOfBox(BoxX, BoxY)
            if not revealed[BoxX][BoxY]:
                #Draw covered box
                pygame.draw.rect(DISPLAYSURFACE, BoxColor, (left, top, BoxSize, BoxSize))
            else:
                # Draw the (revealed) icon
                shape, color = GetShapeAndColor(board, BoxX, BoxY)
                DrawIcon(shape, color, BoxX, BoxY)
                
#Drawing Highlight
def DrawHighlightBox(BoxX, BoxY):
    left, top = LeftTopCoordsOfBox(BoxX, BoxY)
    pygame.draw.rect(DISPLAYSURFACE, BoxHighlightColor, (left - 5, top - 5, BoxSize + 10, BoxSize + 10), 4) #Creates colored outline to help user recognize a covered box is selectable
    
    
#Start Game Animation
def StartGameAnimation(board):
    # Reveal the boxes by boardwidth value at a time row by row
    CoveredBoxes = generateRevealedBoxesData(False)
    boxes = []
    for x in range(BoardWidth):
        for y in range(BoardHeight):
            # append as (x, y) so grouping by BoardWidth produces row-major groups
            boxes.append((x, y))
    BoxGroups = SplitIntoGroupsOf(BoardWidth, boxes)
    
    # Clear the screen to the gameplay background so the reveal
    # animation does not appear over the start screen UI.
    DISPLAYSURFACE.fill(BackgroundColor)
    # Revealing and covering the groups of boxes
    DrawBoard(board, CoveredBoxes)
    for BoxGroup in BoxGroups:
        RevealBoxesAnimation(board, BoxGroup) #Temporarily reveals box cover
        # small pause so the reveal is easier to perceive
        pygame.time.wait(120)
        CoverBoxesAnimation(board, BoxGroup) #Covers box back up
    #PostGameScreen()  #######
     
#Game Won Animation
def GameWonAnimation(board):
    #Flash the Background Color when the player has won
    CoveredBoxes = generateRevealedBoxesData(True)
    color1 = LightBackGroundColor
    color2 = BackgroundColor
    
    for i in range(13):
        color1, color2 = color2, color1 # swap colors
        DISPLAYSURFACE.fill(color1)
        DrawBoard(board, CoveredBoxes)
        pygame.display.update()
        pygame.time.wait(600)
        
        
#Determinig if Player has won game
def HasWon(RevealedBoxes):
    # Returns True if all the *non-decoy* boxes have been revealed.
    # Any coordinates in DECOY_POSITIONS are ignored for win checking.
    for x in range(BoardWidth):
        for y in range(BoardHeight):
            if (x, y) in DECOY_POSITIONS:
                continue
            if not RevealedBoxes[x][y]:
                return False
    return True



def format_time(seconds):
    """Format seconds as M:SS.xx (minutes:seconds.hundredths)."""
    try:
        s = float(seconds)
    except Exception:
        s = 0.0
    minutes = int(s) // 60
    secs = int(s) % 60
    hundredths = int((s - int(s)) * 100)
    return f"{minutes}:{secs:02d}.{hundredths:02d}"


def draw_timer_overlay():
    """Draw the live timer centered at the top of the screen if started.

    For Timed Sprint, this shows a countdown of time remaining.
    For other modes, it shows elapsed time.
    """
    global GAME_START_TICKS, TIMER_FONT, DISPLAYSURFACE, CURRENT_TIME_LIMIT
    if GAME_START_TICKS is None or TIMER_FONT is None:
        return
    try:
        elapsed = (pygame.time.get_ticks() - GAME_START_TICKS) / 1000.0
        # In timed modes, show a clear countdown so it's obvious
        # how much time is left. Otherwise, show elapsed time.
        if CURRENT_TIME_LIMIT is not None:
            remaining = max(0.0, float(CURRENT_TIME_LIMIT) - elapsed)
            text = f"Time left: {int(remaining)}s"
        else:
            text = format_time(elapsed)
        # Use palette-aware primary text color so the timer
        # stays readable in dark and high-contrast modes.
        text_color = primary_text_color()
        surf = TIMER_FONT.render(text, True, text_color)
        padding_x = 16
        padding_y = 8
        box_w = surf.get_width() + padding_x * 2
        box_h = surf.get_height() + padding_y * 2
        box_x = (WindowWidth - box_w) // 2
        box_y = 8
        bg_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(DISPLAYSURFACE, LightBackGroundColor, bg_rect, border_radius=8)
        # Match border to text color for strong contrast on all palettes
        pygame.draw.rect(DISPLAYSURFACE, text_color, bg_rect, 2, border_radius=8)
        DISPLAYSURFACE.blit(surf, (box_x + padding_x, box_y + padding_y))
    except Exception:
        return


def draw_clicks_overlay(used_clicks, limit):
    """Draw remaining click information for limited-click modes."""
    if limit is None:
        return
    try:
        font = pygame.font.SysFont("Arial", 28)
        text = f"Clicks: {used_clicks}/{limit}"
        text_color = primary_text_color()
        surf = font.render(text, True, text_color)
        padding_x = 10
        padding_y = 6
        box_w = surf.get_width() + padding_x * 2
        box_h = surf.get_height() + padding_y * 2
        box_x = 8
        box_y = 8
        bg_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(DISPLAYSURFACE, LightBackGroundColor, bg_rect, border_radius=8)
        pygame.draw.rect(DISPLAYSURFACE, text_color, bg_rect, 2, border_radius=8)
        DISPLAYSURFACE.blit(surf, (box_x + padding_x, box_y + padding_y))
    except Exception:
        return


def draw_endless_overlay(boards_cleared):
    """Overlay showing how many boards have been cleared in Endless Marathon mode."""
    try:
        font = pygame.font.SysFont("Arial", 26)
        text = f"Boards cleared: {boards_cleared}"
        text_color = primary_text_color()
        surf = font.render(text, True, text_color)
        padding_x = 10
        padding_y = 6
        box_w = surf.get_width() + padding_x * 2
        box_h = surf.get_height() + padding_y * 2
        box_x = WindowWidth - box_w - 8
        box_y = WindowHeight - box_h - 8
        bg_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(DISPLAYSURFACE, LightBackGroundColor, bg_rect, border_radius=8)
        pygame.draw.rect(DISPLAYSURFACE, text_color, bg_rect, 2, border_radius=8)
        DISPLAYSURFACE.blit(surf, (box_x + padding_x, box_y + padding_y))
    except Exception:
        return


def draw_combo_overlay(combo_count):
    """Overlay showing the current combo streak for Combo Chain mode."""
    try:
        font = pygame.font.SysFont("Arial", 26)
        text = f"Combo x{combo_count}!"
        surf = font.render(text, True, (255, 215, 0))
        padding_x = 10
        padding_y = 6
        box_w = surf.get_width() + padding_x * 2
        box_h = surf.get_height() + padding_y * 2
        box_x = 8
        box_y = WindowHeight - box_h - 8
        bg_rect = pygame.Rect(box_x, box_y, box_w, box_h)
        pygame.draw.rect(DISPLAYSURFACE, (40, 40, 40), bg_rect, border_radius=8)
        pygame.draw.rect(DISPLAYSURFACE, (255, 215, 0), bg_rect, 2, border_radius=8)
        DISPLAYSURFACE.blit(surf, (box_x + padding_x, box_y + padding_y))
    except Exception:
        return


def PostGameScreen(board=None, elapsed_seconds=0, stats=None, mode_key=None):
    """Show the post-game screen with mode-specific stats.

    stats is an optional dict with keys like:
      - mode_key, clicks_used, click_limit, mismatches, fog_limit,
        time_limit, combo_best, decoys
    """
    global DISPLAYSURFACE, FPSCLOCK, BEST_TIMES
    title_font = pygame.font.SysFont("Arial", 72)
    sub_font = pygame.font.SysFont("Arial", 32)
    stats_font = pygame.font.SysFont("Arial", 26)
    btn_font = pygame.font.SysFont("Arial", 36)

    # Update best time for this mode (if applicable) once per win
    if mode_key is not None and elapsed_seconds and elapsed_seconds > 0:
        current_best = BEST_TIMES.get(mode_key)
        if current_best is None or elapsed_seconds < current_best:
            BEST_TIMES[mode_key] = float(elapsed_seconds)
            save_best_times()

    # keyboard focus between Play Again (0) and Back to Menu (1)
    focused_index = 0

    while True:
        DISPLAYSURFACE.fill(LightBackGroundColor)

        # Card with subtle shadow
        card_w, card_h = 760, 360
        card_x = (WindowWidth - card_w) // 2
        card_y = (WindowHeight - card_h) // 2
        shadow_offset = 8
        shadow_rect = pygame.Rect(card_x + shadow_offset, card_y + shadow_offset, card_w, card_h)
        pygame.draw.rect(DISPLAYSURFACE, (40, 40, 40), shadow_rect, border_radius=14)
        card_rect = pygame.Rect(card_x, card_y, card_w, card_h)
        # Use a darker card background in dark mode so light text
        # stands out, otherwise keep a white card.
        if CURRENT_PALETTE_KEY == 'dark':
            card_bg = LightBackGroundColor
        else:
            card_bg = White
        pygame.draw.rect(DISPLAYSURFACE, card_bg, card_rect, border_radius=14)

        # Figure out mode label
        mode_label = "Mode: Unknown"
        if mode_key is not None:
            for d in DIFFICULTIES:
                if d['key'] == mode_key:
                    mode_label = f"Mode: {d['label']}"
                    break

        # Title and subtitle
        title_surf = title_font.render("Well done!", True, primary_text_color())
        sub_surf = sub_font.render("You cleared the board.", True, secondary_text_color())
        title_rect = title_surf.get_rect(center=(WindowWidth // 2, card_y + 70))
        sub_rect = sub_surf.get_rect(center=(WindowWidth // 2, card_y + 120))
        DISPLAYSURFACE.blit(title_surf, title_rect)
        DISPLAYSURFACE.blit(sub_surf, sub_rect)

        # Core time line
        time_text = f"Time: {format_time(elapsed_seconds)}"
        time_surf = stats_font.render(time_text, True, secondary_text_color())

        # Build mode-specific stat lines
        stat_lines = [mode_label]
        if stats is None:
            stats = {}
        clicks_used = stats.get('clicks_used')
        click_limit = stats.get('click_limit')
        mismatches = stats.get('mismatches')
        fog_limit = stats.get('fog_limit')
        time_limit = stats.get('time_limit')
        combo_best = stats.get('combo_best')
        decoys = stats.get('decoys')

        # Generic primary stat by mode
        if mode_key == 'limited_clicks' and click_limit is not None and clicks_used is not None:
            remaining = max(0, int(click_limit) - int(clicks_used))
            stat_lines.append(f"Clicks used: {clicks_used} / {click_limit} (left: {remaining})")
        elif mode_key == 'timed_sprint' and time_limit is not None:
            stat_lines.append(f"Sprint limit: {int(time_limit)} seconds")
        elif mode_key == 'fog_of_war' and fog_limit is not None and mismatches is not None:
            stat_lines.append(f"Mismatches used: {mismatches} / {fog_limit}")
        elif mode_key == 'combo_chain' and combo_best is not None:
            stat_lines.append(f"Best combo streak: x{combo_best}")
        elif mode_key == 'decoy_tiles' and decoys is not None:
            stat_lines.append(f"Decoy tiles on board: {decoys}")
        else:
            if clicks_used is not None:
                stat_lines.append(f"Total flips: {clicks_used}")

        # For timed modes other than Timed Sprint, add limit info under the time
        if time_limit is not None and mode_key != 'timed_sprint':
            stat_lines.append(f"Timer setting: {int(time_limit)} seconds")

        # Lay out time + stats block
        block_top = card_y + 160
        time_rect = time_surf.get_rect(center=(WindowWidth // 2, block_top))
        DISPLAYSURFACE.blit(time_surf, time_rect)

        y = block_top + 40
        for line in stat_lines:
            s = stats_font.render(line, True, primary_text_color())
            r = s.get_rect(center=(WindowWidth // 2, y))
            DISPLAYSURFACE.blit(s, r)
            y += 28

        # Buttons (Play = green, Quit = red)
        btn_w, btn_h = 220, 64
        btn_y = card_y + card_h - btn_h - 36
        spacing = 36
        play_rect = pygame.Rect(card_x + card_w // 2 - btn_w - spacing // 2, btn_y, btn_w, btn_h)
        quit_rect = pygame.Rect(card_x + card_w // 2 + spacing // 2, btn_y, btn_w, btn_h)

        mx, my = pygame.mouse.get_pos()
        play_hover = play_rect.collidepoint((mx, my))
        quit_hover = quit_rect.collidepoint((mx, my))

        play_color = (100, 200, 100) if play_hover else (40, 180, 40)
        quit_color = (240, 120, 120) if quit_hover else (220, 60, 60)

        pygame.draw.rect(DISPLAYSURFACE, play_color, play_rect, border_radius=10)
        pygame.draw.rect(DISPLAYSURFACE, quit_color, quit_rect, border_radius=10)
        pygame.draw.rect(DISPLAYSURFACE, BoxColor, play_rect, 2, border_radius=10)
        pygame.draw.rect(DISPLAYSURFACE, BoxColor, quit_rect, 2, border_radius=10)

        play_label = btn_font.render("Play Again", True, White)
        quit_label = btn_font.render("Back to Menu", True, White)
        DISPLAYSURFACE.blit(play_label, play_label.get_rect(center=play_rect.center))
        DISPLAYSURFACE.blit(quit_label, quit_label.get_rect(center=quit_rect.center))

        # keyboard focus highlight
        if focused_index == 0:
            fr = play_rect.inflate(8, 8)
        else:
            fr = quit_rect.inflate(8, 8)
        pygame.draw.rect(DISPLAYSURFACE, BoxHighlightColor, fr, 3, border_radius=12)

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == KEYUP and event.key == K_ESCAPE:
                pygame.quit()
                sys.exit()
            elif event.type == KEYDOWN:
                # Arrow/WASD switches focus; Enter/Space activates.
                if event.key in (K_LEFT, K_RIGHT, K_UP, K_DOWN, K_a, K_d, K_w, K_s):
                    focused_index = 1 - focused_index
                elif event.key in (K_RETURN, K_SPACE):
                    if focused_index == 0:
                        # trigger Play Again
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        card_surface = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                        if CURRENT_PALETTE_KEY == 'dark':
                            card_bg = LightBackGroundColor
                        else:
                            card_bg = White
                        pygame.draw.rect(card_surface, card_bg, pygame.Rect(0, 0, card_w, card_h), border_radius=14)
                        t_surf = title_font.render("Well done!", True, primary_text_color())
                        s_surf = sub_font.render("You cleared the board.", True, secondary_text_color())
                        time_text = f"Time: {format_time(elapsed_seconds)}"
                        time_surf_local = stats_font.render(time_text, True, secondary_text_color())
                        t_rect = t_surf.get_rect(center=(card_w // 2, 80))
                        s_rect = s_surf.get_rect(center=(card_w // 2, 130))
                        time_rect_local = time_surf_local.get_rect(center=(card_w // 2, 180))
                        card_surface.blit(t_surf, t_rect)
                        card_surface.blit(s_surf, s_rect)
                        card_surface.blit(time_surf_local, time_rect_local)
                        p_rect_local = pygame.Rect(card_w // 2 - btn_w - spacing // 2, card_h - btn_h - 36, btn_w, btn_h)
                        q_rect_local = pygame.Rect(card_w // 2 + spacing // 2, card_h - btn_h - 36, btn_w, btn_h)
                        pygame.draw.rect(card_surface, (40, 180, 40), p_rect_local, border_radius=10)
                        pygame.draw.rect(card_surface, (220, 60, 60), q_rect_local, border_radius=10)
                        pl = btn_font.render("Play Again", True, White)
                        ql = btn_font.render("Quit", True, White)
                        card_surface.blit(pl, pl.get_rect(center=p_rect_local.center))
                        card_surface.blit(ql, ql.get_rect(center=q_rect_local.center))
                        card_center = (card_x + card_w // 2, card_y + card_h // 2)
                        fade_color = LightBackGroundColor
                        particles = []
                        for _ in range(40):
                            vx = random.uniform(-6.0, 6.0)
                            vy = random.uniform(-10.0, -3.0)
                            life = random.randint(18, 30)
                            color = random.choice([(255, 215, 0), (255, 235, 59), (255, 193, 7), (255, 255, 255)])
                            particles.append({
                                'pos': [card_center[0], card_center[1] - 20],
                                'vel': [vx, vy],
                                'life': life,
                                'max_life': life,
                                'color': color,
                            })
                        steps = 20
                        for i in range(steps + 1):
                            frac = i / steps
                            scale = 1.0 - 0.9 * frac
                            new_w = max(1, int(card_w * scale))
                            new_h = max(1, int(card_h * scale))
                            DISPLAYSURFACE.fill(BackgroundColor)
                            if board is not None:
                                DrawBoard(board, generateRevealedBoxesData(True))
                            for p in particles:
                                if p['life'] <= 0:
                                    continue
                                p['pos'][0] += p['vel'][0]
                                p['pos'][1] += p['vel'][1]
                                p['vel'][1] += 0.5
                                p['life'] -= 1
                                a = max(0, p['life'] / p['max_life'])
                                col = (int(p['color'][0] * a), int(p['color'][1] * a), int(p['color'][2] * a))
                                pygame.draw.circle(DISPLAYSURFACE, col, (int(p['pos'][0]), int(p['pos'][1])), int(4 * a) + 1)
                            scaled = pygame.transform.smoothscale(card_surface, (new_w, new_h))
                            blit_x = card_center[0] - new_w // 2
                            blit_y = card_center[1] - new_h // 2
                            DISPLAYSURFACE.blit(scaled, (blit_x, blit_y))
                            overlay = pygame.Surface((WindowWidth, WindowHeight))
                            overlay.fill(fade_color)
                            overlay_alpha = int(255 * frac)
                            overlay.set_alpha(overlay_alpha)
                            DISPLAYSURFACE.blit(overlay, (0, 0))
                            pygame.display.update()
                            FPSCLOCK.tick(FPS)
                        return 'play'
                    else:
                        try:
                            if SOUND_ENABLED and CLICK_SOUND:
                                CLICK_SOUND.play()
                        except Exception:
                            pass
                        pygame.time.wait(120)
                        return 'start'
            elif event.type == MOUSEBUTTONUP and event.button == 1:
                if play_rect.collidepoint(event.pos):
                    # play click sound if available
                    try:
                        if SOUND_ENABLED and CLICK_SOUND:
                            CLICK_SOUND.play()
                    except Exception:
                        pass
                    # Pre-render the current card onto a surface so we can scale it smoothly
                    card_surface = pygame.Surface((card_w, card_h), pygame.SRCALPHA)
                    # card background using current palette
                    if CURRENT_PALETTE_KEY == 'dark':
                        card_bg = LightBackGroundColor
                    else:
                        card_bg = White
                    pygame.draw.rect(card_surface, card_bg, pygame.Rect(0, 0, card_w, card_h), border_radius=14)
                    # title, subtitle & time on card_surface (simplified for the animation)
                    t_surf = title_font.render("Well done!", True, primary_text_color())
                    s_surf = sub_font.render("You cleared the board.", True, secondary_text_color())
                    time_text = f"Time: {format_time(elapsed_seconds)}"
                    time_surf_local = stats_font.render(time_text, True, secondary_text_color())
                    t_rect = t_surf.get_rect(center=(card_w // 2, 80))
                    s_rect = s_surf.get_rect(center=(card_w // 2, 130))
                    time_rect_local = time_surf_local.get_rect(center=(card_w // 2, 180))
                    card_surface.blit(t_surf, t_rect)
                    card_surface.blit(s_surf, s_rect)
                    card_surface.blit(time_surf_local, time_rect_local)
                    # draw buttons onto card_surface
                    p_rect_local = pygame.Rect(card_w // 2 - btn_w - spacing // 2, card_h - btn_h - 36, btn_w, btn_h)
                    q_rect_local = pygame.Rect(card_w // 2 + spacing // 2, card_h - btn_h - 36, btn_w, btn_h)
                    pygame.draw.rect(card_surface, (40, 180, 40), p_rect_local, border_radius=10)
                    pygame.draw.rect(card_surface, (220, 60, 60), q_rect_local, border_radius=10)
                    pl = btn_font.render("Play Again", True, White)
                    ql = btn_font.render("Quit", True, White)
                    card_surface.blit(pl, pl.get_rect(center=p_rect_local.center))
                    card_surface.blit(ql, ql.get_rect(center=q_rect_local.center))

                    # Combined shrink + colored fade animation
                    card_center = (card_x + card_w // 2, card_y + card_h // 2)
                    fade_color = LightBackGroundColor  # fade to a light warm color
                    # prepare particles for pop
                    particles = []
                    for _ in range(40):
                        vx = random.uniform(-6.0, 6.0)
                        vy = random.uniform(-10.0, -3.0)
                        life = random.randint(18, 30)
                        color = random.choice([(255, 215, 0), (255, 235, 59), (255, 193, 7), (255, 255, 255)])
                        particles.append({
                            'pos': [card_center[0], card_center[1] - 20],
                            'vel': [vx, vy],
                            'life': life,
                            'max_life': life,
                            'color': color,
                        })

                    steps = 20
                    for i in range(steps + 1):
                        frac = i / steps
                        scale = 1.0 - 0.9 * frac  # shrink to 10% size
                        new_w = max(1, int(card_w * scale))
                        new_h = max(1, int(card_h * scale))
                        # draw background
                        DISPLAYSURFACE.fill(BackgroundColor)
                        # redraw the final revealed board if available
                        if board is not None:
                            DrawBoard(board, generateRevealedBoxesData(True))
                        else:
                            # no board supplied; just draw a cleared background
                            pass
                        # update and draw particles
                        for p in particles:
                            if p['life'] <= 0:
                                continue
                            p['pos'][0] += p['vel'][0]
                            p['pos'][1] += p['vel'][1]
                            p['vel'][1] += 0.5  # gravity
                            p['life'] -= 1
                            a = max(0, p['life'] / p['max_life'])
                            col = (int(p['color'][0] * a), int(p['color'][1] * a), int(p['color'][2] * a))
                            pygame.draw.circle(DISPLAYSURFACE, col, (int(p['pos'][0]), int(p['pos'][1])), int(4 * a) + 1)
                        # (no trophy) -- only particles + card shrink/fade
                        # draw scaled card
                        scaled = pygame.transform.smoothscale(card_surface, (new_w, new_h))
                        blit_x = card_center[0] - new_w // 2
                        blit_y = card_center[1] - new_h // 2
                        DISPLAYSURFACE.blit(scaled, (blit_x, blit_y))
                        # overlay fade (increase alpha)
                        overlay = pygame.Surface((WindowWidth, WindowHeight))
                        overlay.fill(fade_color)
                        overlay_alpha = int(255 * frac)
                        overlay.set_alpha(overlay_alpha)
                        DISPLAYSURFACE.blit(overlay, (0, 0))
                        pygame.display.update()
                        FPSCLOCK.tick(FPS)
                    return 'play'
                elif quit_rect.collidepoint(event.pos):
                    try:
                        if CLICK_SOUND:
                            CLICK_SOUND.play()
                    except Exception:
                        pass
                    # return to Start screen instead of quitting the app
                    pygame.time.wait(120)
                    return 'start'

        pygame.display.update()
        FPSCLOCK.tick(FPS)


def EndlessSummaryScreen(boards_cleared, total_time, best_combo):
    """Summary screen shown after quitting Endless Marathon runs."""
    title_font = pygame.font.SysFont("Arial", 64)
    stats_font = pygame.font.SysFont("Arial", 28)
    btn_font = pygame.font.SysFont("Arial", 34)

    while True:
        DISPLAYSURFACE.fill(LightBackGroundColor)

        card_w, card_h = 760, 320
        card_x = (WindowWidth - card_w) // 2
        card_y = (WindowHeight - card_h) // 2
        shadow_offset = 8
        shadow_rect = pygame.Rect(card_x + shadow_offset, card_y + shadow_offset, card_w, card_h)
        pygame.draw.rect(DISPLAYSURFACE, (40, 40, 40), shadow_rect, border_radius=14)
        card_rect = pygame.Rect(card_x, card_y, card_w, card_h)
        if CURRENT_PALETTE_KEY == 'dark':
            card_bg = LightBackGroundColor
        else:
            card_bg = White
        pygame.draw.rect(DISPLAYSURFACE, card_bg, card_rect, border_radius=14)

        title_surf = title_font.render("Endless Summary", True, primary_text_color())
        title_rect = title_surf.get_rect(center=(WindowWidth // 2, card_y + 70))
        DISPLAYSURFACE.blit(title_surf, title_rect)

        y = card_y + 130
        line_spacing = 32
        lines = [
            f"Boards cleared: {boards_cleared}",
        ]
        if total_time and total_time > 0:
            lines.append(f"Total time: {format_time(total_time)}")
        if best_combo and best_combo > 1:
            lines.append(f"Best combo streak: x{best_combo}")

        for line in lines:
            s = stats_font.render(line, True, primary_text_color())
            r = s.get_rect(center=(WindowWidth // 2, y))
            DISPLAYSURFACE.blit(s, r)
            y += line_spacing

        # Single Back to Menu button
        btn_w, btn_h = 260, 60
        btn_rect = pygame.Rect(card_x + (card_w - btn_w) // 2, card_y + card_h - btn_h - 32, btn_w, btn_h)
        mx, my = pygame.mouse.get_pos()
        hover = btn_rect.collidepoint((mx, my))
        btn_color = (80, 120, 200) if hover else (60, 90, 170)
        pygame.draw.rect(DISPLAYSURFACE, btn_color, btn_rect, border_radius=10)
        pygame.draw.rect(DISPLAYSURFACE, BoxColor, btn_rect, 2, border_radius=10)
        label = btn_font.render("Back to Menu", True, White)
        DISPLAYSURFACE.blit(label, label.get_rect(center=btn_rect.center))

        for event in pygame.event.get():
            if event.type == QUIT:
                pygame.quit()
                sys.exit()
            elif event.type == KEYUP:
                if event.key in (K_ESCAPE, K_RETURN, K_SPACE):
                    return
            elif event.type == MOUSEBUTTONUP and event.button == 1:
                if btn_rect.collidepoint(event.pos):
                    return

        pygame.display.update()
        FPSCLOCK.tick(FPS)


def ShowOutOfClicksOverlay(used, limit):
    """Simple overlay shown when the player runs out of clicks in limited-click mode."""
    msg_font = pygame.font.SysFont("Arial", 64)
    sub_font = pygame.font.SysFont("Arial", 32)
    DISPLAYSURFACE.fill(LightBackGroundColor)
    msg = msg_font.render("Out of clicks!", True, primary_text_color())
    sub = sub_font.render(f"You used {used} / {limit} clicks.", True, secondary_text_color())
    msg_rect = msg.get_rect(center=(WindowWidth // 2, WindowHeight // 2 - 30))
    sub_rect = sub.get_rect(center=(WindowWidth // 2, WindowHeight // 2 + 30))
    DISPLAYSURFACE.blit(msg, msg_rect)
    DISPLAYSURFACE.blit(sub, sub_rect)
    pygame.display.update()
    pygame.time.wait(1500)


def ShowTimeUpOverlay(limit_seconds):
    """Overlay shown when the player runs out of time in Timed Sprint mode."""
    msg_font = pygame.font.SysFont("Arial", 64)
    sub_font = pygame.font.SysFont("Arial", 32)
    DISPLAYSURFACE.fill(LightBackGroundColor)
    msg = msg_font.render("Time's up!", True, primary_text_color())
    sub = sub_font.render(f"You had {int(limit_seconds)} seconds.", True, secondary_text_color())
    msg_rect = msg.get_rect(center=(WindowWidth // 2, WindowHeight // 2 - 30))
    sub_rect = sub.get_rect(center=(WindowWidth // 2, WindowHeight // 2 + 30))
    DISPLAYSURFACE.blit(msg, msg_rect)
    DISPLAYSURFACE.blit(sub, sub_rect)
    pygame.display.update()
    pygame.time.wait(1500)


def ShowFogOverlay(used, limit):
    """Overlay shown when the player loses to the fog (too many mismatches)."""
    msg_font = pygame.font.SysFont("Arial", 64)
    sub_font = pygame.font.SysFont("Arial", 32)
    DISPLAYSURFACE.fill(LightBackGroundColor)
    msg = msg_font.render("The fog has taken over!", True, primary_text_color())
    sub = sub_font.render(f"Mismatches: {used} / {limit}.", True, secondary_text_color())
    msg_rect = msg.get_rect(center=(WindowWidth // 2, WindowHeight // 2 - 30))
    sub_rect = sub.get_rect(center=(WindowWidth // 2, WindowHeight // 2 + 30))
    DISPLAYSURFACE.blit(msg, msg_rect)
    DISPLAYSURFACE.blit(sub, sub_rect)
    pygame.display.update()
    pygame.time.wait(1500)


def AutoPlayAndCapture(output_path='postgame_screenshot.png'):
    """Auto-play a full game by revealing known pairs and save a post-game screenshot.
    This is used for automated verification and exits after saving the image.
    """
    global FPSCLOCK, DISPLAYSURFACE
    pygame.init()
    FPSCLOCK = pygame.time.Clock()
    DISPLAYSURFACE = pygame.display.set_mode((WindowWidth, WindowHeight))

    board = getRandomizedBoard()
    # Build mapping from icon -> list of coords
    positions = {}
    for x in range(BoardWidth):
        for y in range(BoardHeight):
            icon = board[x][y]
            positions.setdefault(icon, []).append((x, y))

    RevealedBoxes = generateRevealedBoxesData(False)
    DISPLAYSURFACE.fill(BackgroundColor)
    DrawBoard(board, RevealedBoxes)
    pygame.display.update()

    # start stopwatch for autoplay run
    start_ticks = pygame.time.get_ticks()

    # Reveal each matching pair in sequence
    for icon, coords in positions.items():
        if len(coords) < 2:
            continue
        a, b = coords[0], coords[1]
        RevealBoxesAnimation(board, [a])
        RevealedBoxes[a[0]][a[1]] = True
        RevealBoxesAnimation(board, [b])
        RevealedBoxes[b[0]][b[1]] = True
        # small pause so drawing completes
        pygame.time.wait(100)

    # Trigger win animation
    GameWonAnimation(board)

    # compute elapsed time
    elapsed_seconds = (pygame.time.get_ticks() - start_ticks) / 1000.0

    # Draw the post-game card once and save screenshot (styled same as interactive screen)
    DISPLAYSURFACE.fill(LightBackGroundColor)
    # styled card & shadow
    card_w, card_h = 720, 320
    card_x = (WindowWidth - card_w) // 2
    card_y = (WindowHeight - card_h) // 2
    shadow_offset = 8
    shadow_rect = pygame.Rect(card_x + shadow_offset, card_y + shadow_offset, card_w, card_h)
    pygame.draw.rect(DISPLAYSURFACE, (40, 40, 40), shadow_rect, border_radius=14)
    card_rect = pygame.Rect(card_x, card_y, card_w, card_h)
    pygame.draw.rect(DISPLAYSURFACE, White, card_rect, border_radius=14)

    title_font = pygame.font.SysFont("Arial", 72)
    sub_font = pygame.font.SysFont("Arial", 36)
    btn_font = pygame.font.SysFont("Arial", 36)
    title_surf = title_font.render("Congratulations!", True, primary_text_color())
    sub_surf = sub_font.render("You won the Memory Puzzle", True, secondary_text_color())
    time_text = f"Time: {format_time(elapsed_seconds)}"
    time_surf = sub_font.render(time_text, True, secondary_text_color())
    title_rect = title_surf.get_rect(center=(WindowWidth // 2, card_y + 80))
    sub_rect = sub_surf.get_rect(center=(WindowWidth // 2, card_y + 140))
    time_rect = time_surf.get_rect(center=(WindowWidth // 2, card_y + 180))
    DISPLAYSURFACE.blit(title_surf, title_rect)
    DISPLAYSURFACE.blit(sub_surf, sub_rect)
    DISPLAYSURFACE.blit(time_surf, time_rect)

    btn_w, btn_h = 220, 64
    btn_y = card_y + card_h - btn_h - 36
    spacing = 36
    play_rect = pygame.Rect(card_x + card_w // 2 - btn_w - spacing // 2, btn_y, btn_w, btn_h)
    quit_rect = pygame.Rect(card_x + card_w // 2 + spacing // 2, btn_y, btn_w, btn_h)
    pygame.draw.rect(DISPLAYSURFACE, (40, 180, 40), play_rect, border_radius=10)
    pygame.draw.rect(DISPLAYSURFACE, (220, 60, 60), quit_rect, border_radius=10)
    pygame.draw.rect(DISPLAYSURFACE, BoxColor, play_rect, 2, border_radius=10)
    pygame.draw.rect(DISPLAYSURFACE, BoxColor, quit_rect, 2, border_radius=10)
    play_label = btn_font.render("Play Again", True, White)
    quit_label = btn_font.render("Quit", True, White)
    DISPLAYSURFACE.blit(play_label, play_label.get_rect(center=play_rect.center))
    DISPLAYSURFACE.blit(quit_label, quit_label.get_rect(center=quit_rect.center))

    pygame.display.update()
    # Save a screenshot for inspection
    try:
        pygame.image.save(DISPLAYSURFACE, output_path)
    except Exception:
        pass
    # Clean up and exit
    pygame.time.wait(200)
    pygame.quit()
    print(f"Saved post-game screenshot to {output_path}")

# Main Function
if __name__ == '__main__':
    # Support an automated run for verification: run with `--auto-play` to generate
    # a post-game screenshot and exit.
    if '--auto-play' in sys.argv:
        AutoPlayAndCapture()
    else:
        main()
        
        
        