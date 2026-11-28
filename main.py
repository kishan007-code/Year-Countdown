
from datetime import date, datetime
from zoneinfo import ZoneInfo
from pathlib import Path
import random
import json
import textwrap

from manim import *
from quotes import TIME_QUOTES
from quote_manager import get_daily_quote

quote_data = get_daily_quote()

quote = quote_data["quote"]
author = quote_data["author"]

#manim -p main.py YearProgress
# ==========================================
# PROJECT PATHS
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

QUOTE_FILE = BASE_DIR / "quotes.txt"
HISTORY_FILE = BASE_DIR / "quote_history.json"
AUDIO_FILE = BASE_DIR / "clipp.MP3"



# ==========================================
# BRAND LOGO SETTINGS
# ==========================================

LOGO_FILE = BASE_DIR / "assets" / "k7wht.png"

# Change these whenever you want
LOGO_WIDTH = 5.2
LOGO_MAX_HEIGHT = 1.6
LOGO_Y_OFFSET = 0.0
LOGO_OPACITY = 1.0


# ==========================================
# VIDEO CONFIGURATION
# ==========================================

config.pixel_width = 1080
config.pixel_height = 1920
config.frame_width = 9
config.frame_height = 16
config.frame_rate = 30
config.background_color = "#080808"


# ==========================================
# DATE CALCULATOR
# ==========================================

def calculate_year_progress(target_date):

    year = target_date.year

    total_days = (
        366 if (
            year % 400 == 0 or
            (year % 4 == 0 and year % 100 != 0)
        )
        else 365
    )

    day_number = target_date.timetuple().tm_yday

    percentage = day_number / total_days

    return day_number, total_days, percentage


# ==========================================
# QUOTATION MANAGER
# ==========================================


def get_random_quote():

    history_file = HISTORY_FILE
    today = date.today()

    history = {}

    if history_file.exists():
        with open(history_file, "r", encoding="utf-8") as f:
            history = json.load(f)

    # Keep only quotations used within the last 10 days
    history = {
        quote_id: used_date
        for quote_id, used_date in history.items()
        if (today - date.fromisoformat(used_date)).days < 10
    }

    # Exclude recently used quotations
    available = [
        q for q in TIME_QUOTES
        if str(q["id"]) not in history
    ]

    selected = random.choice(available)

    history[str(selected["id"])] = today.isoformat()

    with open(history_file, "w", encoding="utf-8") as f:
        json.dump(history, f, indent=4)

    return selected



# ==========================================
# MAIN ANIMATION
# ==========================================

class YearProgress(Scene):

    def construct(self):

        # Automatically use today's date
        target_date = datetime.now(
            ZoneInfo("Asia/Kathmandu")
        ).date()
        day, total_days, target = calculate_year_progress(
            target_date
        )

        # Select a unique quotation
        quote = get_random_quote()

        # ==================================
        # YEAR TITLE
        # ==================================

        year_title = Text(
            str(target_date.year),
            font_size=76,
            color=WHITE
        )

        year_title.move_to(UP * 5)

        # ==================================
        # DATE DISPLAY
        # ==================================

        date_text = Text(
            target_date.strftime("%B %d, %Y"),
            font_size=30,
            color=GRAY_B
        )

        date_text.next_to(
            year_title,
            DOWN,
            buff=0.35
        )
        
        

        # ==================================
        # PROGRESS TRACKER
        # ==================================

        progress = ValueTracker(0)

        # ==================================
        # PERCENTAGE DISPLAY
        # ==================================

        percentage_group = always_redraw(
            lambda: VGroup(

                DecimalNumber(
                    progress.get_value() * 100,
                    num_decimal_places=1,
                    font_size=112,
                    color=WHITE
                ),

                Text(
                    "%",
                    font_size=48,
                    color=GRAY_B
                )

            ).arrange(
                RIGHT,
                buff=0.08
            ).move_to(UP * 1.8)
        )

        # ==================================
        # BRAND LOGO
        # ==================================

        if not LOGO_FILE.exists():
            raise FileNotFoundError(
                f"Logo not found: {LOGO_FILE}"
            )

        logo = ImageMobject(str(LOGO_FILE))

        # Fit within the dimensions
        logo.scale_to_fit_width(LOGO_WIDTH)

        if logo.height > LOGO_MAX_HEIGHT:
            logo.scale_to_fit_height(LOGO_MAX_HEIGHT)

        logo.set_opacity(LOGO_OPACITY)

        # Automatically position between date and percentage
        logo_y = (
            date_text.get_bottom()[1]
            + percentage_group.get_top()[1]
        ) / 2

        logo.move_to(
            [0, logo_y + LOGO_Y_OFFSET, 0]
        )

        # Independent reveal tracker
        logo_reveal = ValueTracker(0)

        # Cover the unrevealed portion of the logo.
        # The cover shrinks from left to right.

        def create_logo_mask():

            remaining_width = max(
                0.001,
                logo.width * (1 - logo_reveal.get_value())
            )

            mask = Rectangle(
                width=remaining_width,
                height=logo.height + 0.04,
                stroke_width=0,
                fill_color=config.background_color,
                fill_opacity=1
            )

            mask.move_to([
                logo.get_right()[0] - remaining_width / 2,
                logo.get_center()[1],
                0
            ])

            return mask

        logo_mask = always_redraw(create_logo_mask)
        
        

        # ==================================
        # LOADING BAR
        # ==================================

        bar_width = 7
        bar_height = 0.48

        bar_center = UP * 0.2

        bar_left = (
            bar_center + LEFT * (bar_width / 2)
        )

        bar_background = Rectangle(
            width=bar_width,
            height=bar_height,
            stroke_color="#D0D0D0",
            stroke_width=2,
            fill_color="#171717",
            fill_opacity=1
        )

        bar_background.move_to(bar_center)

        # ==================================
        # GLOW
        # ==================================

        def create_glow():

            p = progress.get_value()

            width = max(0.001, bar_width * p)

            center = bar_left + RIGHT * (width / 2)

            glow = VGroup()

            layers = [
                (1.05, 0.025),
                (0.85, 0.035),
                (0.68, 0.045),
                (0.55, 0.065),
            ]

            for height, opacity in layers:

                layer = Rectangle(
                    width=width + 0.08,
                    height=height,
                    stroke_width=0,
                    fill_color=WHITE,
                    fill_opacity=opacity
                )

                layer.move_to(center)

                glow.add(layer)

            return glow

        bar_glow = always_redraw(create_glow)

        # ==================================
        # FILLED BAR
        # ==================================

        bar_fill = always_redraw(
            lambda: Rectangle(
                width=max(
                    0.001,
                    bar_width * progress.get_value()
                ),
                height=bar_height,
                stroke_width=0,
                fill_color="#F5F1F0",
                fill_opacity=1
            ).move_to(
                bar_left + RIGHT * (
                    max(
                        0.001,
                        bar_width * progress.get_value()
                    ) / 2
                )
            )
        )

        # ==================================
        # BAR OUTLINE
        # ==================================

        bar_outline = Rectangle(
            width=bar_width,
            height=bar_height,
            stroke_color="#D0D0D0",
            stroke_width=2,
            fill_opacity=0
        )

        bar_outline.move_to(bar_center)

        # ==================================
        # DAY COUNTER
        # ==================================

        day_group = always_redraw(
            lambda: VGroup(

                Integer(
                    round(progress.get_value() * day),
                    font_size=54,
                    color=WHITE
                ),

                Text(
                    "/",
                    font_size=48,
                    color=GRAY_B
                ),

                Integer(
                    total_days,
                    font_size=48,
                    color=GRAY_B
                )

            ).arrange(
                RIGHT,
                buff=0.18
            ).move_to(DOWN * 0.8)
        )

        days_lost_label = Text(
            "DAYS LOST",
            font_size=24,
            color=GRAY_B
        )
        days_lost_label.move_to(DOWN * 1.65)


        
        # ==========================================
        # QUOTATION DISPLAY
        # ==========================================

        wrapped_quote = textwrap.fill(
            quote["quote"],
            width=32
        )

        line_count = len(wrapped_quote.splitlines())

        quote_font_size = max(
            27,
            min(36, 36 - max(0, line_count - 2) * 2)
        )

        quote_text = Text(
            wrapped_quote,
            font_size=quote_font_size,
            color="#F4F4F4",
            line_spacing=0.85
        )

        author_text = Text(
            f"— {quote['author']}",
            font_size=25,
            color="#9999A3"
        )

        quote_group = VGroup(
            quote_text,
            author_text
        ).arrange(
            DOWN,
            buff=0.25
        )

        quote_group.move_to(DOWN * 3.5)

        # ==========================================
        # VIDEO TIMELINE
        # ==========================================

        # 0–2 seconds: Introduction

        self.play(
            FadeIn(year_title, shift=UP * 0.3),
            FadeIn(date_text),
            run_time=1
        )

        self.play(
            FadeIn(percentage_group),
            FadeIn(day_group),
            FadeIn(bar_background),
            run_time=1.5
        )

        # 2–4 seconds: Loading animation + sound

        if not AUDIO_FILE.exists():
            raise FileNotFoundError(
                f"Audio file not found: {AUDIO_FILE}"
            )

        self.add_sound(str(AUDIO_FILE))

        self.add(
            logo,
            logo_mask,
            bar_glow,
            bar_fill,
            bar_outline
        )

        self.play(
            progress.animate.set_value(target),
            logo_reveal.animate.set_value(1),
            run_time=2,
            rate_func=smooth
        )
        
        self.play(
            FadeIn(days_lost_label),
            run_time=0.35
        )

        # 4–5.5 seconds: Final progress display

        self.wait(0.75)

        # 5.5–7 seconds: Quotation + author

        self.play(
            FadeIn(quote_group, shift=UP * 0.2),
            run_time=0.6
        )

        self.wait(3.5)
