
import json
import math
import random

from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

from quotes import TIME_QUOTES


# ==========================================
# CONFIGURATION
# ==========================================

BASE_DIR = Path(__file__).resolve().parent

STATE_FILE = BASE_DIR / "quote_state.json"

NEPAL_TZ = ZoneInfo("Asia/Kathmandu")

RECENT_DAYS = 10

RESET_PERCENTAGE = 0.70


# ==========================================
# STATE MANAGEMENT
# ==========================================

def load_state():

    if not STATE_FILE.exists():
        return {
            "cycle_used_ids": [],
            "recent": [],
            "last_date": None,
            "last_quote_id": None
        }

    with open(STATE_FILE, "r", encoding="utf-8") as file:
        return json.load(file)


def save_state(state):

    temp_file = STATE_FILE.with_suffix(".tmp")

    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(state, file, indent=4, ensure_ascii=False)

    temp_file.replace(STATE_FILE)


# ==========================================
# QUOTATION SELECTION
# ==========================================

def get_daily_quote():

    today = datetime.now(NEPAL_TZ).date()

    quotes = TIME_QUOTES

    if not quotes:
        raise RuntimeError("Quotation library is empty.")

    # IDs must be unique.
    quote_map = {
        str(item["id"]): item
        for item in quotes
    }

    if len(quote_map) != len(quotes):
        raise RuntimeError("Duplicate quotation IDs found.")

    state = load_state()

    # --------------------------------------
    # REUSE TODAY'S QUOTE ON RERUN
    # --------------------------------------

    if state.get("last_date") == today.isoformat():

        last_id = str(state.get("last_quote_id"))

        if last_id in quote_map:
            return quote_map[last_id]

    # --------------------------------------
    # REMOVE OLD HISTORY
    # --------------------------------------

    cutoff = today - timedelta(days=RECENT_DAYS)

    recent = [
        item
        for item in state.get("recent", [])
        if (
            date.fromisoformat(item["date"]) > cutoff
            and str(item["id"]) in quote_map
        )
    ]

    recent_ids = {
        str(item["id"])
        for item in recent
    }

    # --------------------------------------
    # CHECK 70% CYCLE LIMIT
    # --------------------------------------

    cycle_used = set(
        map(str, state.get("cycle_used_ids", []))
    )

    reset_limit = math.ceil(
        len(quotes) * RESET_PERCENTAGE
    )

    if len(cycle_used) >= reset_limit:
        cycle_used.clear()

    # --------------------------------------
    # FIND ELIGIBLE QUOTES
    # --------------------------------------

    candidates = [
        item
        for item in quotes
        if (
            str(item["id"]) not in cycle_used
            and str(item["id"]) not in recent_ids
        )
    ]

    # If the remaining cycle is exhausted,
    # begin a fresh cycle.
    if not candidates:

        cycle_used.clear()

        candidates = [
            item
            for item in quotes
            if str(item["id"]) not in recent_ids
        ]

    if not candidates:
        raise RuntimeError(
            "Not enough unique quotations to "
            "maintain the 10-day no-repeat rule."
        )

    # --------------------------------------
    # SELECT RANDOM QUOTE
    # --------------------------------------

    selected = random.choice(candidates)

    selected_id = str(selected["id"])

    cycle_used.add(selected_id)

    recent.append({
        "id": selected_id,
        "date": today.isoformat()
    })

    # --------------------------------------
    # SAVE STATE
    # --------------------------------------

    state = {
        "cycle_used_ids": sorted(cycle_used),
        "recent": recent,
        "last_date": today.isoformat(),
        "last_quote_id": selected_id
    }

    save_state(state)

    return selected


# ==========================================
# TEST
# ==========================================

if __name__ == "__main__":

    quote = get_daily_quote()

    print("\nToday's quotation:\n")

    print(f'"{quote["quote"]}"')

    print(f'— {quote["author"]}')

    print("\nQuotation state saved.")
