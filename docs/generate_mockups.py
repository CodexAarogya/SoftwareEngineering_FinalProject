"""
Generates mockup preview images of the Streamlit frontend for the README.
Not part of the application itself -- documentation tooling only.
"""

from PIL import Image, ImageDraw, ImageFont

F_DIR = "/usr/share/fonts/truetype/dejavu/"
def font(name, size):
    return ImageFont.truetype(F_DIR + name, size)

F_TITLE = font("DejaVuSans-Bold.ttf", 26)
F_H2 = font("DejaVuSans-Bold.ttf", 20)
F_BODY = font("DejaVuSans.ttf", 15)
F_SMALL = font("DejaVuSans.ttf", 13)
F_BOLD_SMALL = font("DejaVuSans-Bold.ttf", 14)
F_MONO = font("DejaVuSansMono.ttf", 14)

W, H = 1200, 760

# Color palette (Streamlit-ish light theme)
BG = (255, 255, 255)
SIDEBAR_BG = (240, 242, 246)
BORDER = (222, 226, 230)
TEXT = (38, 39, 48)
MUTED = (110, 114, 125)
PRIMARY = (255, 75, 75)       # streamlit red accent
GREEN = (33, 150, 83)
GREEN_BG = (223, 245, 232)
ORANGE = (176, 108, 0)
ORANGE_BG = (255, 244, 219)
BLUE_BG = (219, 236, 255)
BLUE = (13, 90, 176)
CARD_BG = (250, 250, 251)


def base_canvas():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    return img, d


def sidebar(d, active_label, username="alice"):
    d.rectangle([0, 0, 260, H], fill=SIDEBAR_BG)
    d.line([260, 0, 260, H], fill=BORDER, width=2)
    d.text((24, 24), "Expense Manager", font=F_H2, fill=TEXT)
    d.text((24, 60), f"Logged in as {username}", font=F_SMALL, fill=MUTED)

    d.rounded_rectangle([24, 92, 236, 124], radius=6, outline=BORDER, width=1)
    d.text((36, 100), "Logout", font=F_BODY, fill=TEXT)

    d.text((24, 150), "Navigate", font=F_BOLD_SMALL, fill=MUTED)
    items = ["Add Expense", "Expenses", "Budgets", "Dashboard", "AI Assistant", "Insights"]
    y = 180
    for it in items:
        if it == active_label:
            d.rounded_rectangle([16, y - 6, 244, y + 26], radius=6, fill=(255, 235, 235))
            d.ellipse([28, y + 2, 40, y + 14], fill=PRIMARY)
            d.text((50, y), it, font=F_BOLD_SMALL, fill=PRIMARY)
        else:
            d.ellipse([28, y + 2, 40, y + 14], outline=MUTED, width=1)
            d.text((50, y), it, font=F_BODY, fill=TEXT)
        y += 40


def card(d, x, y, w, h, fill=CARD_BG, outline=BORDER):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=fill, outline=outline, width=1)


def save(img, name):
    path = f"/home/claude/expense_system/docs/screenshots/{name}.png"
    img.save(path)
    print("saved", path)


# ============================================================
# 1. Login / Register screen
# ============================================================
img, d = base_canvas()
d.text((40, 40), "💰 Expense Manager — Login", font=F_TITLE, fill=TEXT)

# Tabs
d.rectangle([40, 100, 300, 140], fill=(255, 255, 255), outline=BORDER)
d.rectangle([40, 100, 170, 140], fill=(255, 235, 235))
d.line([40, 138, 170, 138], fill=PRIMARY, width=3)
d.text((80, 112), "Login", font=F_BODY, fill=PRIMARY)
d.text((205, 112), "Register", font=F_BODY, fill=MUTED)

card(d, 40, 160, 480, 300)
d.text((64, 185), "Username", font=F_SMALL, fill=MUTED)
d.rounded_rectangle([64, 205, 480, 240], radius=6, outline=BORDER, fill=(255, 255, 255))
d.text((76, 214), "alice", font=F_BODY, fill=TEXT)

d.text((64, 260), "Password", font=F_SMALL, fill=MUTED)
d.rounded_rectangle([64, 280, 480, 315], radius=6, outline=BORDER, fill=(255, 255, 255))
d.text((76, 289), "••••••••", font=F_BODY, fill=TEXT)

d.rounded_rectangle([64, 340, 220, 380], radius=6, fill=PRIMARY)
d.text((110, 352), "Login", font=F_BOLD_SMALL, fill=(255, 255, 255))

d.text((40, 480), "New here? Switch to the Register tab to create an account.", font=F_SMALL, fill=MUTED)
save(img, "01_login")

# ============================================================
# 2. Add Expense screen
# ============================================================
img, d = base_canvas()
sidebar(d, "Add Expense")
x0 = 300
d.text((x0, 40), "➕ Add Expense", font=F_TITLE, fill=TEXT)

card(d, x0, 100, 700, 420)
fields = [
    ("Title", "Starbucks coffee"),
    ("Amount", "15.00"),
    ("Description", "Morning coffee with client"),
    ("Category (leave blank to auto-categorize)", ""),
]
y = 130
for label, val in fields:
    d.text((x0 + 24, y), label, font=F_SMALL, fill=MUTED)
    d.rounded_rectangle([x0 + 24, y + 20, x0 + 676, y + 58], radius=6, outline=BORDER, fill=(255, 255, 255))
    if val:
        d.text((x0 + 36, y + 30), val, font=F_BODY, fill=TEXT)
    y += 80

d.rounded_rectangle([x0 + 24, y + 10, x0 + 220, y + 52], radius=6, fill=PRIMARY)
d.text((x0 + 60, y + 22), "Add Expense", font=F_BOLD_SMALL, fill=(255, 255, 255))

# success toast
card(d, x0, 560, 700, 60, fill=GREEN_BG, outline=GREEN)
d.text((x0 + 20, 580), "✓  Added 'Starbucks coffee' under category  Food", font=F_BODY, fill=GREEN)
save(img, "02_add_expense")

# ============================================================
# 3. Expenses list
# ============================================================
img, d = base_canvas()
sidebar(d, "Expenses")
x0 = 300
d.text((x0, 40), "📋 Your Expenses", font=F_TITLE, fill=TEXT)

table_x, table_y, table_w = x0, 110, 830
headers = ["date", "title", "category", "amount", "description"]
col_w = [110, 220, 150, 110, 240]
rows = [
    ["2026-07-19", "Starbucks coffee", "Food", "15.00", "Morning coffee with client"],
    ["2026-07-19", "restaurant dinner", "Food", "20.00", ""],
    ["2026-07-15", "Uber ride", "Transport", "8.50", "Airport pickup"],
    ["2026-07-10", "Netflix subscription", "Entertainment", "12.99", "Monthly"],
    ["2026-07-05", "Rent", "Rent", "650.00", "July rent"],
]
d.rectangle([table_x, table_y, table_x + table_w, table_y + 36], fill=(240, 242, 246))
cx = table_x
for h, w in zip(headers, col_w):
    d.text((cx + 10, table_y + 8), h, font=F_BOLD_SMALL, fill=TEXT)
    cx += w
ry = table_y + 36
for i, row in enumerate(rows):
    rowfill = (255, 255, 255) if i % 2 == 0 else (250, 250, 251)
    d.rectangle([table_x, ry, table_x + table_w, ry + 34], fill=rowfill)
    cx = table_x
    for val, w in zip(row, col_w):
        d.text((cx + 10, ry + 8), val, font=F_SMALL, fill=TEXT)
        cx += w
    ry += 34
d.rectangle([table_x, table_y, table_x + table_w, ry], outline=BORDER, width=1)
save(img, "03_expenses_list")

# ============================================================
# 4. Budgets + Alerts screen
# ============================================================
img, d = base_canvas()
sidebar(d, "Budgets")
x0 = 300
d.text((x0, 40), "🎯 Budgets", font=F_TITLE, fill=TEXT)

d.text((x0, 100), "Category", font=F_SMALL, fill=MUTED)
d.rounded_rectangle([x0, 120, x0 + 330, 158], radius=6, outline=BORDER, fill=(255, 255, 255))
d.text((x0 + 12, 130), "Food", font=F_BODY, fill=TEXT)

d.text((x0 + 350, 100), "Budget Amount", font=F_SMALL, fill=MUTED)
d.rounded_rectangle([x0 + 350, 120, x0 + 680, 158], radius=6, outline=BORDER, fill=(255, 255, 255))
d.text((x0 + 362, 130), "10.00", font=F_BODY, fill=TEXT)

d.rounded_rectangle([x0, 172, x0 + 170, 210], radius=6, fill=PRIMARY)
d.text((x0 + 30, 182), "Set Budget", font=F_BOLD_SMALL, fill=(255, 255, 255))

d.text((x0, 240), "Current Budgets", font=F_H2, fill=TEXT)
card(d, x0, 270, 500, 60)
d.text((x0 + 20, 290), "Food", font=F_BODY, fill=TEXT)
d.text((x0 + 300, 290), "10.00", font=F_BODY, fill=TEXT)

d.text((x0, 355), "🚨 Budget Alerts", font=F_H2, fill=TEXT)
card(d, x0, 390, 700, 70, fill=ORANGE_BG, outline=ORANGE)
d.text((x0 + 20, 415), "Budget alert: 'Food' spending has reached 350% of the 10.00", font=F_SMALL, fill=ORANGE)
d.text((x0 + 20, 435), "budget (spent 35.00).", font=F_SMALL, fill=ORANGE)
save(img, "04_budgets_alerts")

# ============================================================
# 5. Dashboard
# ============================================================
img, d = base_canvas()
sidebar(d, "Dashboard")
x0 = 300
d.text((x0, 40), "📊 Monthly Dashboard", font=F_TITLE, fill=TEXT)

card(d, x0, 100, 300, 100)
d.text((x0 + 20, 118), "TOTAL SPENT THIS MONTH", font=F_SMALL, fill=MUTED)
d.text((x0 + 20, 145), "706.49", font=font("DejaVuSans-Bold.ttf", 32), fill=TEXT)

# Bar chart
chart_x, chart_y, chart_w, chart_h = x0, 240, 420, 280
card(d, chart_x, chart_y, chart_w, chart_h)
d.text((chart_x + 16, chart_y + 12), "Bar Chart", font=F_BOLD_SMALL, fill=TEXT)
bars = [("Food", 35, PRIMARY), ("Transport", 8.5, (66, 133, 244)), ("Entertainment", 13, (255, 171, 64)), ("Rent", 650, (76, 175, 80))]
max_val = max(v for _, v, _ in bars)
bx = chart_x + 40
bw = 70
baseline = chart_y + chart_h - 40
for label, val, color in bars:
    bar_h = int((val / max_val) * (chart_h - 100))
    d.rectangle([bx, baseline - bar_h, bx + bw, baseline], fill=color)
    d.text((bx, baseline + 8), label, font=F_SMALL, fill=TEXT)
    bx += bw + 25

# Breakdown table
tbl_x = x0 + 440
card(d, tbl_x, 240, 390, 280)
d.text((tbl_x + 16, 252), "Breakdown", font=F_BOLD_SMALL, fill=TEXT)
d.line([tbl_x + 16, 280, tbl_x + 374, 280], fill=BORDER)
by = 292
for label, val, color in bars:
    d.ellipse([tbl_x + 16, by + 3, tbl_x + 28, by + 15], fill=color)
    d.text((tbl_x + 40, by), label, font=F_BODY, fill=TEXT)
    d.text((tbl_x + 300, by), f"{val:.2f}", font=F_BODY, fill=TEXT)
    by += 40
save(img, "05_dashboard")

# ============================================================
# 6. AI Assistant
# ============================================================
img, d = base_canvas()
sidebar(d, "AI Assistant")
x0 = 300
d.text((x0, 40), "🤖 AI Assistant", font=F_TITLE, fill=TEXT)

d.text((x0, 110), "Ask something (e.g. 'What's my forecast for next month?')", font=F_SMALL, fill=MUTED)
d.rounded_rectangle([x0, 130, x0 + 700, 168], radius=6, outline=BORDER, fill=(255, 255, 255))
d.text((x0 + 12, 140), "What's my forecast for next month?", font=F_BODY, fill=TEXT)

d.rounded_rectangle([x0, 182, x0 + 110, 220], radius=6, fill=PRIMARY)
d.text((x0 + 38, 192), "Ask", font=F_BOLD_SMALL, fill=(255, 255, 255))

card(d, x0, 260, 700, 70, fill=BLUE_BG, outline=BLUE)
d.text((x0 + 20, 285), "Based on your recent spending, I estimate you'll spend about", font=F_SMALL, fill=BLUE)
d.text((x0 + 20, 305), "706.49 next month.", font=F_SMALL, fill=BLUE)
save(img, "06_ai_assistant")

# ============================================================
# 7. Insights
# ============================================================
img, d = base_canvas()
sidebar(d, "Insights")
x0 = 300
d.text((x0, 40), "💡 Smart Spending Insights", font=F_TITLE, fill=TEXT)

insights = [
    "Your highest spending category this month is 'Food' (35.00).",
    "Projected spending for next month: ~706.49.",
    "Warning: 'Food' is at 350% of its budget.",
]
y = 110
for ins in insights:
    card(d, x0, y, 700, 55, fill=BLUE_BG, outline=BLUE)
    d.text((x0 + 20, y + 18), ins, font=F_BODY, fill=BLUE)
    y += 70
save(img, "07_insights")

print("All mockups generated.")
