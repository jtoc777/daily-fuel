#!/usr/bin/env python3
"""Dependency-free reference logic for the public Daily Fuel data contract.

No credentials, network, database server, or writes to a user's tracker. The
chat assistant uses its authorized storage adapter. This CLI works on a private
JSON snapshot kept outside version control and offers reproducible calculations.
"""
import argparse
import json
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

ACTIVE = {"confirmed", "estimate"}
STATUSES = ACTIVE | {"pending", "void", "record_only"}
METRICS = {"food", "calories", "protein", "fiber", "weight", "hydration", "vegetables", "workouts", "reading", "progress_photo"}


def load_schema():
    with Path(__file__).with_name("schema.json").open(encoding="utf-8") as f:
        return json.load(f)


def setup_next(*, read=False, write=False, approved=False, tracker_exists=False,
               private_verified=False, schema_ok=False, onboarded=False):
    """Small state machine the setup interview can follow, without side effects."""
    if not (read and write):
        return "need_storage"
    if not approved:
        return "need_approval"
    if not tracker_exists:
        return "create_private_tracker"
    if not private_verified:
        return "need_private_verification"
    if not schema_ok:
        return "verify_schema"
    return "ready" if onboarded else "resume_onboarding"


def _day(value):
    if not isinstance(value, str):
        raise ValueError("Date must be ISO YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as e:
        raise ValueError("Date must be ISO YYYY-MM-DD") from e
    if parsed.isoformat() != value:
        raise ValueError("Date must be ISO YYYY-MM-DD")
    return parsed


def local_date(tz, moment=None):
    """Resolve 'today' in the owner's timezone, not the server's timezone."""
    try:
        zone = ZoneInfo(tz)
    except (TypeError, ZoneInfoNotFoundError) as e:
        raise ValueError("An IANA timezone is required") from e
    moment = moment or datetime.now(timezone.utc)
    if moment.tzinfo is None:
        raise ValueError("Provide an offset-aware timestamp")
    return moment.astimezone(zone).date().isoformat()


def _text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{field} is required")
    return value.strip()


def _number(value, field, *, strictly_positive=False):
    if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value):
        raise ValueError(f"{field} must be a finite number")
    if value < 0 or (strictly_positive and value == 0):
        raise ValueError(f"{field} must be {'positive' if strictly_positive else 'nonnegative'}")
    return float(value)


def _optional_number(value, field, *, strictly_positive=False):
    return None if value is None or value == "" else _number(
        value, field, strictly_positive=strictly_positive)


def validate_food(row):
    """Return (kcal, protein grams, fiber grams or None), or None for pending/void/record_only.

    Nutrition is scaled from a known reference quantity, in the SAME unit.
    Unknown fiber remains unknown. Reject invalid active rows instead of quietly
    calculating a misleading total. A pending row can have missing data.
    """
    _text(row.get("entry_id"), "entry_id")
    _day(row.get("date"))
    _text(row.get("food"), "food")
    status = row.get("status")
    if status not in STATUSES:
        raise ValueError("Invalid food status")
    if status not in ACTIVE:
        return None
    quantity = _number(row.get("quantity"), "quantity", strictly_positive=True)
    basis_quantity = _number(row.get("basis_quantity"), "basis_quantity", strictly_positive=True)
    unit = _text(row.get("unit"), "unit")
    if unit != _text(row.get("basis_unit"), "basis_unit"):
        raise ValueError("Normalize quantity and basis to the same unit before logging")
    kcal = _optional_number(row.get("basis_kcal"), "basis_kcal")
    protein = _optional_number(row.get("basis_protein_g"), "basis_protein_g")
    fiber = _optional_number(row.get("basis_fiber_g"), "basis_fiber_g")
    if all(value is None for value in (kcal, protein, fiber)):
        raise ValueError("Active food must have at least one sourced nutrient; use record_only or pending")
    _text(row.get("source"), "nutrition source or estimate assumption")
    factor = quantity / basis_quantity
    return tuple(None if value is None else factor * value for value in (kcal, protein, fiber))


def _unique(rows, field):
    seen = set()
    for row in rows:
        key = _text(row.get(field), field)
        if key in seen:
            raise ValueError(f"Duplicate {field}: {key}; reconcile the tracker before calculating")
        seen.add(key)


def apply_entry(rows, row):
    """Append once with a stable ID, treating an exact retry as a no-op."""
    _unique(rows, "entry_id")
    validate_food(row)
    for old in rows:
        if old["entry_id"] == row["entry_id"]:
            if old == row:
                return [dict(item) for item in rows]
            raise ValueError("Existing entry ID differs; verify and explicitly correct it instead")
    return [dict(item) for item in rows] + [dict(row)]


def correct_entry(rows, entry_id, replacement):
    _unique(rows, "entry_id")
    if replacement.get("entry_id") != entry_id:
        raise ValueError("Correction must keep the original entry ID")
    validate_food(replacement)
    if not any(row["entry_id"] == entry_id for row in rows):
        raise ValueError("Entry not found; do not append a guessed correction")
    return [dict(replacement) if row["entry_id"] == entry_id else dict(row) for row in rows]


def tracked_metrics(settings):
    """Explicit opt-ins; no inferred desire to track weight or eat at a deficit."""
    raw = settings.get("tracked_metrics", "")
    if isinstance(raw, str):
        metrics = {value.strip() for value in raw.split(",") if value.strip()}
    elif isinstance(raw, list):
        metrics = set(raw)
    else:
        raise ValueError("tracked_metrics must be a comma-separated list")
    if not metrics <= METRICS:
        raise ValueError("Unrecognized tracked metric")
    return metrics


def daily_summary(food_rows, days, settings, day):
    """Observed subtotals screened against explicitly chosen metrics."""
    _day(day)
    selected = tracked_metrics(settings)
    _unique(food_rows, "entry_id")
    _unique(days, "date")
    for item in days:
        _day(item["date"])
    daily = next((item for item in days if item["date"] == day), {})
    active = []
    pending = estimated = record_only = 0
    for row in food_rows:
        _day(row.get("date"))
        if row["date"] != day:
            continue
        values = validate_food(row)
        if row["status"] == "pending":
            pending += 1
        elif row["status"] == "record_only":
            record_only += 1
        elif row["status"] in ACTIVE:
            active.append(values)
            estimated += int(row["status"] == "estimate")

    by_metric = {
        metric: [v[i] for v in active if v[i] is not None]
        for i, metric in enumerate(("calories", "protein", "fiber"))
    }
    total = {metric: sum(values) if values else None for metric, values in by_metric.items()}
    unknown = {metric: len(active) + record_only - len(values) for metric, values in by_metric.items()}
    kcal = total["calories"]
    protein = total["protein"]
    kcal_target = _optional_number(settings.get("calorie_target_kcal"), "calorie_target_kcal", strictly_positive=True) if "calories" in selected else None
    protein_target = _optional_number(settings.get("protein_target_g"), "protein_target_g", strictly_positive=True) if "protein" in selected else None

    active_or_recorded = bool(active or record_only)
    food_complete = daily.get("food_log_complete") is True and active_or_recorded and pending == 0
    missing_selected = any(unknown[metric] for metric in selected & by_metric.keys())
    complete = food_complete and not missing_selected
    return {
        "date": day,
        "logged_rows": len(active),
        "record_only_count": record_only,
        "pending_count": pending,
        "estimated_count": estimated,
        "logged_kcal": kcal if "calories" in selected else None,
        "logged_protein_g": protein if "protein" in selected else None,
        "known_fiber_g": total["fiber"] if "fiber" in selected else None,
        "fiber_unknown_count": unknown["fiber"] if "fiber" in selected else None,
        "kcal_unknown_count": unknown["calories"] if "calories" in selected else None,
        "protein_unknown_count": unknown["protein"] if "protein" in selected else None,
        "remaining_kcal": kcal_target - kcal if kcal_target is not None and kcal is not None else None,
        "remaining_protein_g": protein_target - protein if protein_target is not None and protein is not None else None,
        "complete": complete,
        "remaining_is_provisional": not complete or estimated > 0,
        "weight_lb": _optional_number(daily.get("weight_lb"), "weight_lb", strictly_positive=True) if "weight" in selected else None,
        "water_ml": _optional_number(daily.get("water_ml"), "water_ml") if "hydration" in selected else None,
        "vegetable_servings": _optional_number(daily.get("vegetable_servings"), "vegetable_servings") if "vegetables" in selected else None,
    }


def _avg(values):
    return sum(values) / len(values) if values else None


def two_week_review(food_rows, days, settings, end_date):
    """Two fixed windows ending on end_date, inclusive; selected metrics only."""
    selected = tracked_metrics(settings)
    use_weight = "weight" in selected
    use_intake = bool({"calories", "protein"} & selected)
    end = _day(end_date)
    dates = [(end - timedelta(days=delta)).isoformat() for delta in range(13, -1, -1)]
    observed = [daily_summary(food_rows, days, settings, day) for day in dates]

    def week(items):
        result = {"start": items[0]["date"], "end": items[-1]["date"]}
        if use_weight:
            weights = [day["weight_lb"] for day in items if day["weight_lb"] is not None]
            result.update(weigh_ins=len(weights), avg_weight_lb=_avg(weights))
        if use_intake:
            complete = [day for day in items if day["complete"]]
            result.update(complete_intake_days=len(complete),
                          estimated_entries_on_complete_days=sum(day["estimated_count"] for day in complete))
            if "calories" in selected:
                result["avg_kcal"] = _avg([day["logged_kcal"] for day in complete if day["logged_kcal"] is not None])
            if "protein" in selected:
                result["avg_protein_g"] = _avg([day["logged_protein_g"] for day in complete if day["logged_protein_g"] is not None])
        return result

    first, second = week(observed[:7]), week(observed[7:])
    enough_weights = use_weight and first["weigh_ins"] >= 4 and second["weigh_ins"] >= 4
    enough_intake = use_intake and first["complete_intake_days"] >= 5 and second["complete_intake_days"] >= 5
    result = {
        "week_1": first, "week_2": second,
        "enough_data": (use_weight or use_intake) and (not use_weight or enough_weights) and (not use_intake or enough_intake),
        "note": "Review selected trends and recovery; no automatic target change.",
    }
    if use_weight:
        result["weight_change_lb"] = second["avg_weight_lb"] - first["avg_weight_lb"] if enough_weights else None
    return result


def challenge_summary(daily, settings):
    """Optional unofficial 75 Hard checklist; blank is unknown, safety is primary.

    It reports observed conditions and never infers a completed/failed
    challenge day from silence or sets targets, resets dates, or gives medical
    advice. The owner must explicitly attest to their result.
    """
    if settings.get("challenge_preset") != "75-hard":
        return None

    def achieved(field, minimum):
        value = _optional_number(daily.get(field), field)
        return None if value is None else value >= minimum

    def flag(field):
        value = daily.get(field)
        if value is None or value == "":
            return None
        if value is not True and value is not False:
            raise ValueError(f"{field} must be a boolean or blank")
        return value

    def all_known(*values):
        return False if False in values else (True if all(value is True for value in values) else None)

    outdoors = [flag("workout_1_outdoors"), flag("workout_2_outdoors")]
    outdoors_met = True if True in outdoors else (False if all(value is False for value in outdoors) else None)
    checklist = {
        "plain_water_rule": achieved("plain_water_ml", 3785.411784),
        "two_workouts_rule": all_known(achieved("workout_1_min", 45), achieved("workout_2_min", 45),
                                      outdoors_met, flag("workouts_continuous"), flag("workouts_separated_3h")),
        "reading_rule": all_known(achieved("reading_pages", 10), flag("reading_qualifies")),
        "photo_rule": flag("progress_photo_done"),
        "diet_rule": all_known(flag("diet_followed"), flag("no_alcohol"), flag("no_cheat_meals")),
    }
    attestation = daily.get("challenge_day_attestation")
    if attestation == "not_completed":
        status = "recorded_not_completed"
    elif attestation == "complete":
        status = "recorded_complete" if all(value is True for value in checklist.values()) else "needs_review"
    elif attestation in (None, ""):
        status = "unknown"
    else:
        raise ValueError("Invalid challenge attestation")
    return {"checklist": checklist, "status": status}


def grocery_list(ingredients, selections):
    """Multiply per-serving ingredient quantities and merge only equal units.

    selections: {meal_id: planned servings}. Ingredient names are trimmed and
    case-folded; distinct preparations/units stay separate instead of guessing
    conversions. Quantities are not rounded to store package sizes.
    """
    totals = {}
    known_ids = {row.get("meal_id") for row in ingredients}
    if set(selections) - known_ids:
        raise ValueError("A selected meal is not in the meal library")
    for meal_id, count in selections.items():
        _number(count, f"servings for {meal_id}", strictly_positive=True)
    for row in ingredients:
        if row.get("meal_id") not in selections:
            continue
        ingredient = _text(row.get("ingredient"), "ingredient")
        unit = _text(row.get("unit"), "unit")
        key = (" ".join(ingredient.casefold().split()), unit)
        quantity = _optional_number(row.get("quantity"), "quantity", strictly_positive=True)
        if key not in totals:
            totals[key] = dict(ingredient=ingredient, unit=unit, quantity=None)
        if quantity is None:
            totals[key]["unknown_count"] = totals[key].get("unknown_count", 0) + 1
        else:
            totals[key]["quantity"] = (totals[key]["quantity"] or 0) + quantity * selections[row["meal_id"]]
    return [totals[key] for key in sorted(totals)]


def expand_meal(ingredients, meal_id, servings, day, event_id, meal="meal"):
    """Prepare Food rows for an explicit saved-meal consumption event.

    Deterministic IDs allow replay checks after a failed/uncertain tool write.
    Caller must reuse the SAME event_id for a retry, not for a later meal.
    Does not write to storage.
    """
    _day(day)
    _text(event_id, "event_id")
    factor = _number(servings, "servings", strictly_positive=True)
    matching = [row for row in ingredients if row.get("meal_id") == meal_id]
    if not matching:
        raise ValueError("Meal not found")
    _unique(matching, "ingredient_id")
    result = []
    for row in matching:
        quantity = _optional_number(row.get("quantity"), "quantity", strictly_positive=True)
        status = row.get("status")
        record = {
            "entry_id": f"{event_id}:{row['ingredient_id']}",
            "date": day,
            "meal": meal,
            "food": _text(row.get("ingredient"), "ingredient"),
            "quantity": quantity * factor if quantity is not None else None,
            "unit": row.get("unit"),
            "basis_quantity": row.get("basis_quantity"),
            "basis_unit": row.get("basis_unit"),
            "basis_kcal": row.get("basis_kcal"),
            "basis_protein_g": row.get("basis_protein_g"),
            "basis_fiber_g": row.get("basis_fiber_g"),
            "source": row.get("source"),
            "status": status,
            "notes": f"Saved meal: {meal_id}; {servings} serving(s)" +
                     (f"; {row['notes']}" if row.get("notes") else ""),
        }
        validate_food(record)
        result.append(record)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    for command in ("summary", "review"):
        tool = sub.add_parser(command)
        tool.add_argument("snapshot", help="Path to a private JSON export outside this repo")
        tool.add_argument("date", help="Local date YYYY-MM-DD; review uses this as inclusive end")
    grocery = sub.add_parser("grocery")
    grocery.add_argument("snapshot", help="Path to a private JSON export outside this repo")
    grocery.add_argument("selections", help='JSON object e.g. {"sample_meal":2}')
    args = parser.parse_args()
    with Path(args.snapshot).open(encoding="utf-8") as f:
        data = json.load(f)
    if args.command == "summary":
        result = daily_summary(data["food"], data["days"], data["settings"], args.date)
        day = next((item for item in data["days"] if item["date"] == args.date), {})
        checklist = challenge_summary(day, data["settings"])
        if checklist is not None:
            result["challenge"] = checklist
    elif args.command == "review":
        result = two_week_review(data["food"], data["days"], data["settings"], args.date)
    else:
        result = grocery_list(data["meals"], json.loads(args.selections))
    print(json.dumps(result, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
