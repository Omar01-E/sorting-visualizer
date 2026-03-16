import pygame
import time

pygame.init()

# ── Constants ────────────────────────────────────────────────────────────────
WIDTH, HEIGHT = 1000, 650
FPS   = 60
# Speed: delay in seconds between steps. Range: 0.001 (fast) to 0.5 (slow)
DELAY      = 0.05
DELAY_MIN  = 0.001
DELAY_MAX  = 0.5

# Slider geometry (on sort screen bottom panel)
SLIDER_X   = 620
SLIDER_Y   = 0          # set dynamically relative to btn_y
SLIDER_W   = 200
SLIDER_H   = 8
dragging_slider = False

BG       = (15,  15,  30)
BAR      = (0,   180, 255)
COMPARE  = (255, 80,  80)
SORTED   = (0,   255, 140)
PIVOT    = (255, 200, 0)
TEXT_COL = (220, 220, 220)
PANEL_BG = (25,  25,  45)
INPUT_BG = (20,  20,  40)
ACCENT   = (0,   210, 255)
ERR_COL  = (255, 80,  80)
GREEN    = (0,   200, 100)

FONT     = pygame.font.SysFont("Segoe UI", 18)
FONT_BIG = pygame.font.SysFont("Segoe UI", 28, bold=True)
FONT_SM  = pygame.font.SysFont("Segoe UI", 15)
FONT_MED = pygame.font.SysFont("Segoe UI", 20)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Sorting Algorithms Visualizer — Omar EL Akrae")
clock  = pygame.time.Clock()

ALGOS = ["Bubble Sort", "Insertion Sort", "Selection Sort", "Merge Sort", "Quick Sort"]

# ── App state ────────────────────────────────────────────────────────────────
# Screens: "input"  →  "algo"  →  "sort"
screen_state = "input"

# Input screen
input_text   = ""
input_error  = ""
user_array   = []

# Algo select screen
selected_algo = None

# Sort screen
arr          = []
colors       = []
comparisons  = 0
swaps        = 0
running_sort = False
sort_gen     = None
sorted_done  = False
last_step    = 0


# ── Helpers ──────────────────────────────────────────────────────────────────
def draw_button(text, rect, active=False, color=None):
    col    = color or ((0, 140, 200) if active else (40, 40, 70))
    border = ACCENT if active else (80, 80, 120)
    pygame.draw.rect(screen, col,    rect, border_radius=7)
    pygame.draw.rect(screen, border, rect, 2, border_radius=7)
    lbl = FONT_SM.render(text, True, TEXT_COL)
    screen.blit(lbl, (rect[0] + (rect[2] - lbl.get_width())  // 2,
                      rect[1] + (rect[3] - lbl.get_height()) // 2))


def author():
    a = FONT_SM.render("Done by Omar EL Akrae", True, (180, 180, 220))
    screen.blit(a, (WIDTH - a.get_width() - 12, HEIGHT - 20))


def delay_to_ratio(d):
    """Convert delay → slider ratio 0..1  (0=fast, 1=slow, linear in log space)."""
    import math
    lo, hi = math.log(DELAY_MIN), math.log(DELAY_MAX)
    return (math.log(d) - lo) / (hi - lo)

def ratio_to_delay(r):
    import math
    lo, hi = math.log(DELAY_MIN), math.log(DELAY_MAX)
    return math.exp(lo + r * (hi - lo))

def draw_speed_slider(btn_y):
    """Draw the speed slider in the bottom panel."""
    sx   = SLIDER_X
    sy   = btn_y + 14          # vertically centred in the panel
    sw   = SLIDER_W

    # Label
    lbl = FONT_SM.render("Speed:", True, (160, 160, 200))
    screen.blit(lbl, (sx - lbl.get_width() - 8, sy - lbl.get_height() // 2 + SLIDER_H // 2))

    # Track
    pygame.draw.rect(screen, (60, 60, 90), (sx, sy, sw, SLIDER_H), border_radius=4)

    # Fill (left portion = fast = small delay)
    ratio   = delay_to_ratio(DELAY)
    fill_w  = int((1 - ratio) * sw)   # invert: right = slow, left = fast
    if fill_w > 0:
        pygame.draw.rect(screen, ACCENT, (sx, sy, fill_w, SLIDER_H), border_radius=4)

    # Thumb
    thumb_x = sx + int((1 - ratio) * sw)
    pygame.draw.circle(screen, ACCENT,  (thumb_x, sy + SLIDER_H // 2), 9)
    pygame.draw.circle(screen, TEXT_COL,(thumb_x, sy + SLIDER_H // 2), 6)

    # Speed label
    if DELAY <= 0.005:
        speed_txt = "Very Fast"
    elif DELAY <= 0.02:
        speed_txt = "Fast"
    elif DELAY <= 0.08:
        speed_txt = "Medium"
    elif DELAY <= 0.2:
        speed_txt = "Slow"
    else:
        speed_txt = "Very Slow"
    spd = FONT_SM.render(speed_txt, True, (0, 220, 180))
    screen.blit(spd, (sx + sw + 10, sy - spd.get_height() // 2 + SLIDER_H // 2))


# ════════════════════════════════════════════════════════════════════════════
# SCREEN 1 — Input array
# ════════════════════════════════════════════════════════════════════════════
def draw_input_screen():
    screen.fill(BG)

    # Title
    t = FONT_BIG.render("Sorting Algorithms Visualizer", True, ACCENT)
    screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 70))

    sub = FONT_MED.render("Enter your array of numbers to sort", True, (160, 160, 200))
    screen.blit(sub, (WIDTH // 2 - sub.get_width() // 2, 118))

    # Input box
    box_w, box_h = 600, 52
    box_x = WIDTH // 2 - box_w // 2
    box_y = 190
    pygame.draw.rect(screen, INPUT_BG, (box_x, box_y, box_w, box_h), border_radius=8)
    pygame.draw.rect(screen, ACCENT,   (box_x, box_y, box_w, box_h), 2, border_radius=8)

    display = input_text + "|"
    inp_surf = FONT_MED.render(display, True, TEXT_COL)
    screen.blit(inp_surf, (box_x + 14, box_y + (box_h - inp_surf.get_height()) // 2))

    hint = FONT_SM.render("Type numbers separated by spaces or commas  (e.g.  5 3 8 1 9 2)", True, (120, 120, 160))
    screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, box_y + box_h + 12))

    # Error
    if input_error:
        err = FONT_SM.render(input_error, True, ERR_COL)
        screen.blit(err, (WIDTH // 2 - err.get_width() // 2, box_y + box_h + 40))

    # Next button
    btn = pygame.Rect(WIDTH // 2 - 100, 320, 200, 46)
    draw_button("Next  →", btn, color=(0, 160, 80))

    # Preview of parsed array
    if user_array:
        preview = "Parsed: " + str(user_array[:20]) + ("..." if len(user_array) > 20 else "")
        pv = FONT_SM.render(preview, True, (100, 200, 140))
        screen.blit(pv, (WIDTH // 2 - pv.get_width() // 2, 380))

    author()
    pygame.display.flip()


def handle_input_events(event):
    global input_text, input_error, user_array, screen_state

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_BACKSPACE:
            input_text = input_text[:-1]
            input_error = ""
        elif event.key == pygame.K_RETURN:
            try_proceed()
        else:
            if len(input_text) < 200:
                input_text += event.unicode
            input_error = ""

    if event.type == pygame.MOUSEBUTTONDOWN:
        mx, my = event.pos
        btn = pygame.Rect(WIDTH // 2 - 100, 320, 200, 46)
        if btn.collidepoint(mx, my):
            try_proceed()


def try_proceed():
    global user_array, input_error, screen_state
    raw = input_text.replace(",", " ").split()
    if not raw:
        input_error = "Please enter at least 2 numbers."
        return
    try:
        parsed = [int(x) for x in raw]
    except ValueError:
        input_error = "Invalid input — only whole numbers allowed."
        return
    if len(parsed) < 2:
        input_error = "Please enter at least 2 numbers."
        return
    if len(parsed) > 100:
        input_error = "Max 100 numbers allowed."
        return
    user_array   = parsed
    input_error  = ""
    screen_state = "algo"


# ════════════════════════════════════════════════════════════════════════════
# SCREEN 2 — Choose algorithm
# ════════════════════════════════════════════════════════════════════════════
ALGO_DESC = {
    "Bubble Sort":    "Repeatedly swaps adjacent elements.\nSimple but slow — O(n²).",
    "Insertion Sort": "Builds sorted list one item at a time.\nFast on nearly-sorted data — O(n²).",
    "Selection Sort": "Finds minimum and places it first.\nAlways O(n²) regardless of input.",
    "Merge Sort":     "Divides array, sorts halves, merges.\nGuaranteed O(n log n).",
    "Quick Sort":     "Picks a pivot, partitions around it.\nFast in practice — O(n log n) avg.",
}

def draw_algo_screen():
    screen.fill(BG)

    t = FONT_BIG.render("Choose a Sorting Algorithm", True, ACCENT)
    screen.blit(t, (WIDTH // 2 - t.get_width() // 2, 55))

    arr_preview = "Your array: " + str(user_array[:15]) + ("  ..." if len(user_array) > 15 else "")
    pv = FONT_SM.render(arr_preview, True, (120, 180, 255))
    screen.blit(pv, (WIDTH // 2 - pv.get_width() // 2, 100))

    btn_w, btn_h = 340, 70
    gap          = 18
    cols         = 2
    start_x      = WIDTH // 2 - (cols * btn_w + (cols - 1) * gap) // 2
    start_y      = 150

    for idx, algo in enumerate(ALGOS):
        col_i = idx % cols
        row_i = idx // cols
        bx = start_x + col_i * (btn_w + gap)
        by = start_y + row_i * (btn_h + gap)
        active = algo == selected_algo
        col    = (0, 100, 160) if active else (35, 35, 60)
        border = ACCENT if active else (70, 70, 110)
        pygame.draw.rect(screen, col,    (bx, by, btn_w, btn_h), border_radius=10)
        pygame.draw.rect(screen, border, (bx, by, btn_w, btn_h), 2, border_radius=10)

        name = FONT_MED.render(algo, True, TEXT_COL)
        screen.blit(name, (bx + 16, by + 10))

        desc_lines = ALGO_DESC[algo].split("\n")
        for li, line in enumerate(desc_lines):
            d = FONT_SM.render(line, True, (150, 150, 190))
            screen.blit(d, (bx + 16, by + 36 + li * 17))

    # Back & Start buttons
    draw_button("← Back", pygame.Rect(WIDTH // 2 - 230, HEIGHT - 80, 140, 44))
    col = GREEN if selected_algo else (60, 60, 80)
    draw_button("Sort it!  ▶", pygame.Rect(WIDTH // 2 + 90, HEIGHT - 80, 140, 44), color=col)

    if not selected_algo:
        hint = FONT_SM.render("Select an algorithm above to continue", True, (140, 100, 60))
        screen.blit(hint, (WIDTH // 2 - hint.get_width() // 2, HEIGHT - 30))

    author()
    pygame.display.flip()


def handle_algo_events(event):
    global selected_algo, screen_state, arr, colors, comparisons, swaps
    global running_sort, sort_gen, sorted_done, last_step

    if event.type == pygame.MOUSEBUTTONDOWN:
        mx, my = event.pos
        btn_w, btn_h = 340, 70
        gap   = 18
        cols  = 2
        start_x = WIDTH // 2 - (cols * btn_w + (cols - 1) * gap) // 2
        start_y = 150

        for idx, algo in enumerate(ALGOS):
            col_i = idx % cols
            row_i = idx // cols
            bx = start_x + col_i * (btn_w + gap)
            by = start_y + row_i * (btn_h + gap)
            if bx <= mx <= bx + btn_w and by <= my <= by + btn_h:
                selected_algo = algo
                return

        # Back
        if pygame.Rect(WIDTH // 2 - 230, HEIGHT - 80, 140, 44).collidepoint(mx, my):
            screen_state = "input"
            return

        # Sort it
        if pygame.Rect(WIDTH // 2 + 90, HEIGHT - 80, 140, 44).collidepoint(mx, my) and selected_algo:
            # Load user array into sort screen
            max_val = max(user_array)
            scale   = (HEIGHT - 160) / max_val if max_val > 0 else 1
            arr          = [int(v * scale) for v in user_array]
            colors       = [BAR] * len(arr)
            comparisons  = 0
            swaps        = 0
            running_sort = False
            sort_gen     = None
            sorted_done  = False
            last_step    = 0
            screen_state = "sort"


# ════════════════════════════════════════════════════════════════════════════
# SCREEN 3 — Sort visualizer
# ════════════════════════════════════════════════════════════════════════════
def draw_sort_screen():
    screen.fill(BG)

    # Top panel
    pygame.draw.rect(screen, PANEL_BG, (0, 0, WIDTH, 60))
    title = FONT_BIG.render(f"{selected_algo}  —  Your Array", True, ACCENT)
    screen.blit(title, (20, 15))

    stats = FONT.render(f"Comparisons: {comparisons}   Swaps: {swaps}   Elements: {len(user_array)}", True, TEXT_COL)
    screen.blit(stats, (WIDTH - stats.get_width() - 20, 20))

    # Draw bars with original values as labels
    n          = len(arr)
    bar_area_h = HEIGHT - 130
    total_w    = WIDTH - 60
    bar_w      = max(4, total_w // n)
    gap        = 2 if bar_w > 10 else 1
    bar_w      = min(bar_w, (total_w - gap * n) // n)
    x_off      = (WIDTH - (bar_w + gap) * n) // 2

    for i, val in enumerate(arr):
        bh = max(val, 4)
        bh = min(bh, bar_area_h)
        rect = pygame.Rect(
            x_off + i * (bar_w + gap),
            HEIGHT - 70 - bh,
            bar_w,
            bh
        )
        pygame.draw.rect(screen, colors[i], rect, border_radius=2)

        # Show number on bar if wide enough
        if bar_w >= 18:
            lbl = FONT_SM.render(str(user_array[i]), True, BG)
            lx  = rect.x + (bar_w - lbl.get_width()) // 2
            ly  = rect.y + 4
            if rect.height > lbl.get_height() + 6:
                screen.blit(lbl, (lx, ly))

    # Bottom panel
    pygame.draw.rect(screen, PANEL_BG, (0, HEIGHT - 65, WIDTH, 65))
    btn_y = HEIGHT - 50

    # Start / Reset / Back / Change Algo
    btns = [
        ("▶ Start  [Space]", pygame.Rect(20,  btn_y, 160, 36), GREEN if not running_sort and not sorted_done else (60,60,80)),
        ("↺ Reset",          pygame.Rect(192, btn_y, 120, 36), (80, 40, 120)),
        ("← Back",           pygame.Rect(324, btn_y, 120, 36), None),
        ("Change Array",     pygame.Rect(456, btn_y, 140, 36), None),
    ]
    for label, rect, col in btns:
        draw_button(label, rect, color=col)

    draw_speed_slider(btn_y)
    author()

    if sorted_done:
        msg = FONT_BIG.render("Sorted!", True, SORTED)
        screen.blit(msg, (WIDTH // 2 - msg.get_width() // 2, HEIGHT // 2 - 80))

    pygame.display.flip()


def slider_hit(mx, my):
    btn_y = HEIGHT - 50
    sy    = btn_y + 14
    return SLIDER_X - 10 <= mx <= SLIDER_X + SLIDER_W + 10 and sy - 12 <= my <= sy + SLIDER_H + 12

def apply_slider_x(mx):
    global DELAY
    ratio = 1 - max(0.0, min(1.0, (mx - SLIDER_X) / SLIDER_W))
    DELAY = ratio_to_delay(ratio)


def handle_sort_events(event):
    global running_sort, sort_gen, sorted_done, arr, colors, comparisons, swaps
    global screen_state, selected_algo, last_step, dragging_slider, DELAY

    if event.type == pygame.KEYDOWN:
        if event.key == pygame.K_SPACE and not running_sort and not sorted_done:
            sort_gen     = ALGO_MAP[selected_algo]()
            running_sort = True
        # [ and ] to adjust speed with keyboard
        if event.key == pygame.K_LEFTBRACKET:
            DELAY = min(DELAY * 1.5, DELAY_MAX)
        if event.key == pygame.K_RIGHTBRACKET:
            DELAY = max(DELAY / 1.5, DELAY_MIN)

    if event.type == pygame.MOUSEBUTTONDOWN:
        mx, my = event.pos
        if slider_hit(mx, my):
            dragging_slider = True
            apply_slider_x(mx)
            return

        btn_y  = HEIGHT - 50

        # Start
        if pygame.Rect(20, btn_y, 160, 36).collidepoint(mx, my) and not running_sort and not sorted_done:
            sort_gen     = ALGO_MAP[selected_algo]()
            running_sort = True

        # Reset
        elif pygame.Rect(192, btn_y, 120, 36).collidepoint(mx, my):
            max_val = max(user_array)
            scale   = (HEIGHT - 160) / max_val if max_val > 0 else 1
            arr          = [int(v * scale) for v in user_array]
            colors       = [BAR] * len(arr)
            comparisons  = 0
            swaps        = 0
            running_sort = False
            sort_gen     = None
            sorted_done  = False

        # Back → algo select
        elif pygame.Rect(324, btn_y, 120, 36).collidepoint(mx, my):
            running_sort = False
            screen_state = "algo"

        # Change Array → input
        elif pygame.Rect(456, btn_y, 140, 36).collidepoint(mx, my):
            running_sort  = False
            screen_state  = "input"
            selected_algo = None

    if event.type == pygame.MOUSEMOTION and dragging_slider:
        apply_slider_x(event.pos[0])

    if event.type == pygame.MOUSEBUTTONUP:
        dragging_slider = False


# ── Sorting generators ────────────────────────────────────────────────────────
def bubble_sort():
    global comparisons, swaps
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            colors[j] = COMPARE; colors[j+1] = COMPARE
            comparisons += 1
            yield
            if arr[j] > arr[j+1]:
                arr[j], arr[j+1] = arr[j+1], arr[j]
                user_array[j], user_array[j+1] = user_array[j+1], user_array[j]
                swaps += 1
            colors[j] = BAR; colors[j+1] = BAR
        colors[n - i - 1] = SORTED
    colors[:] = [SORTED] * n


def insertion_sort():
    global comparisons, swaps
    n = len(arr)
    colors[0] = SORTED
    for i in range(1, n):
        key_h = arr[i]; key_v = user_array[i]
        j = i - 1
        colors[i] = COMPARE; yield
        while j >= 0 and arr[j] > key_h:
            comparisons += 1
            arr[j+1] = arr[j]; user_array[j+1] = user_array[j]
            swaps += 1
            colors[j+1] = COMPARE; colors[j] = COMPARE; yield
            colors[j+1] = BAR; j -= 1
        arr[j+1] = key_h; user_array[j+1] = key_v
        colors[j+1] = SORTED
        comparisons += 1
    colors[:] = [SORTED] * n


def selection_sort():
    global comparisons, swaps
    n = len(arr)
    for i in range(n):
        min_idx = i; colors[i] = PIVOT
        for j in range(i+1, n):
            colors[j] = COMPARE; comparisons += 1; yield
            if arr[j] < arr[min_idx]:
                if min_idx != i: colors[min_idx] = BAR
                min_idx = j
            else:
                colors[j] = BAR
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            user_array[i], user_array[min_idx] = user_array[min_idx], user_array[i]
            swaps += 1
        colors[min_idx] = BAR; colors[i] = SORTED
    colors[:] = [SORTED] * n


def merge_sort():
    yield from _merge_sort(0, len(arr) - 1)
    colors[:] = [SORTED] * len(arr)

def _merge_sort(l, r):
    global comparisons, swaps
    if l >= r: return
    m = (l + r) // 2
    yield from _merge_sort(l, m)
    yield from _merge_sort(m+1, r)
    lh = arr[l:m+1];        rh = arr[m+1:r+1]
    lv = user_array[l:m+1]; rv = user_array[m+1:r+1]
    i = j = 0; k = l
    while i < len(lh) and j < len(rh):
        comparisons += 1; colors[k] = COMPARE; yield
        if lh[i] <= rh[j]:
            arr[k] = lh[i]; user_array[k] = lv[i]; i += 1
        else:
            arr[k] = rh[j]; user_array[k] = rv[j]; j += 1
        swaps += 1; colors[k] = SORTED; k += 1
    while i < len(lh):
        arr[k] = lh[i]; user_array[k] = lv[i]; i += 1; colors[k] = SORTED; k += 1; yield
    while j < len(rh):
        arr[k] = rh[j]; user_array[k] = rv[j]; j += 1; colors[k] = SORTED; k += 1; yield


def quick_sort():
    yield from _quick_sort(0, len(arr) - 1)
    colors[:] = [SORTED] * len(arr)

def _quick_sort(l, r):
    global comparisons, swaps
    if l >= r: return
    pivot = arr[r]; colors[r] = PIVOT; i = l - 1
    for j in range(l, r):
        comparisons += 1; colors[j] = COMPARE; yield
        if arr[j] <= pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]
            user_array[i], user_array[j] = user_array[j], user_array[i]
            swaps += 1
        colors[j] = BAR
    arr[i+1], arr[r] = arr[r], arr[i+1]
    user_array[i+1], user_array[r] = user_array[r], user_array[i+1]
    swaps += 1; colors[r] = BAR; colors[i+1] = SORTED; yield
    yield from _quick_sort(l, i)
    yield from _quick_sort(i+2, r)


ALGO_MAP = {
    "Bubble Sort":    bubble_sort,
    "Insertion Sort": insertion_sort,
    "Selection Sort": selection_sort,
    "Merge Sort":     merge_sort,
    "Quick Sort":     quick_sort,
}


# ── Main loop ─────────────────────────────────────────────────────────────────
while True:
    clock.tick(FPS)
    now = time.time()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            exit()

        if screen_state == "input":
            handle_input_events(event)
        elif screen_state == "algo":
            handle_algo_events(event)
        elif screen_state == "sort":
            handle_sort_events(event)

    # Advance sort step
    if screen_state == "sort" and running_sort and sort_gen:
        if now - last_step >= DELAY:
            try:
                next(sort_gen)
                last_step = now
            except StopIteration:
                running_sort = False
                sorted_done  = True

    if screen_state == "input":
        draw_input_screen()
    elif screen_state == "algo":
        draw_algo_screen()
    elif screen_state == "sort":
        draw_sort_screen()
