import copy
import unittest
from datetime import datetime, timezone

from daily_fuel import (
    apply_entry, correct_entry, daily_summary, grocery_list, local_date, expand_meal, challenge_summary,
    setup_next, two_week_review, load_schema, validate_food,
)

def food(entry_id="sample-1", **changes):
    row = dict(entry_id=entry_id, date="2025-04-01", meal="lunch",
               food="Example food", quantity=150, unit="g", basis_quantity=100,
               basis_unit="g", basis_kcal=200, basis_protein_g=20,
               basis_fiber_g=3, status="confirmed", source="Fictional label", notes="")
    row.update(changes)
    return row

class DailyFuelTests(unittest.TestCase):
    def test_setup_requires_access_private_approval(self):
        self.assertEqual(setup_next(read=False, write=False), "need_storage")
        self.assertEqual(setup_next(read=True, write=True), "need_approval")
        self.assertEqual(setup_next(read=True, write=True, approved=True,
                                    tracker_exists=True), "need_private_verification")
        self.assertEqual(setup_next(read=True, write=True, approved=True),
                         "create_private_tracker")

    def test_interrupted_setup_resumes_existing_tracker(self):
        self.assertEqual(setup_next(read=True, write=True, approved=True, tracker_exists=True,
                                    private_verified=True, schema_ok=True), "resume_onboarding")
        self.assertEqual(setup_next(read=True, write=True, approved=True, tracker_exists=True,
                                    private_verified=True, schema_ok=True, onboarded=True), "ready")
        self.assertEqual(setup_next(read=True, write=True, approved=True, tracker_exists=True,
                                    private_verified=True, schema_ok=False), "verify_schema")

    def test_confirmed_food_scaled_from_label(self):
        self.assertEqual(validate_food(food()), (300.0, 30.0, 4.5))

    def test_incomplete_and_unknown_fiber(self):
        self.assertIsNone(validate_food(food(status="pending", quantity=None, source="")))
        self.assertEqual(validate_food(food(basis_fiber_g=None)), (300.0, 30.0, None))
        with self.assertRaises(ValueError):
            validate_food(food(quantity=None))
        with self.assertRaises(ValueError):
            validate_food(food(unit="cup"))
        with self.assertRaises(ValueError):
            validate_food(food(basis_kcal=-1))
        with self.assertRaises(ValueError):
            validate_food(food(source=""))

    def test_zero_is_a_numeric_value_not_missing(self):
        self.assertEqual(validate_food(food(basis_kcal=0, basis_protein_g=0, basis_fiber_g=0)), (0, 0, 0))

    def test_idempotent_append_and_correction(self):
        rows = apply_entry([], food())
        self.assertEqual(len(apply_entry(rows, food())), 1)
        with self.assertRaises(ValueError):
            apply_entry(rows, food(quantity=300))
        corrected = correct_entry(rows, "sample-1", food(quantity=300))
        self.assertEqual(len(corrected), 1)
        self.assertEqual(validate_food(corrected[0]), (600, 60, 9))
        self.assertEqual(rows[0]["quantity"], 150)
        with self.assertRaises(ValueError):
            correct_entry(rows, "missing", food())
        with self.assertRaises(ValueError):
            correct_entry(rows, "sample-1", food("sample-2"))

    def test_summary_no_data_is_not_zero(self):
        output = daily_summary([], [], {"tracked_metrics":"calories,protein,fiber,weight", "calorie_target_kcal": 1950, "protein_target_g": 110}, "2025-04-01")
        self.assertIsNone(output["logged_kcal"])
        self.assertIsNone(output["remaining_kcal"])
        self.assertFalse(output["complete"])

    def test_summary_partial_estimate_pending_void_and_fiber(self):
        rows = [food(), food("sample-2", status="estimate", basis_fiber_g=None),
                food("sample-3", status="pending", source="", quantity=None),
                food("sample-4", status="void"), food("other", date="2025-04-02")]
        days = [dict(date="2025-04-01", weight_lb=162, food_log_complete=True)]
        actual = daily_summary(rows, days, {"tracked_metrics":"calories,protein,fiber,weight", "calorie_target_kcal": 1950, "protein_target_g": 110}, "2025-04-01")
        self.assertEqual(actual["logged_kcal"], 600)
        self.assertEqual(actual["logged_protein_g"], 60)
        self.assertEqual(actual["remaining_kcal"], 1350)
        self.assertEqual(actual["pending_count"], 1)
        self.assertEqual(actual["estimated_count"], 1)
        self.assertEqual(actual["fiber_unknown_count"], 1)
        self.assertEqual(actual["known_fiber_g"], 4.5)
        self.assertFalse(actual["complete"])  # despite user's earlier mark, a pending row remains

    def test_duplicate_ids_and_days_are_errors(self):
        with self.assertRaises(ValueError):
            daily_summary([food(), food()], [], {}, "2025-04-01")
        with self.assertRaises(ValueError):
            daily_summary([], [dict(date="2025-04-01"), dict(date="2025-04-01")], {}, "2025-04-01")

    def test_correction_can_void_without_double_counting(self):
        rows = correct_entry([food()], "sample-1", food(status="void"))
        self.assertIsNone(daily_summary(rows, [], {"tracked_metrics":"calories"}, "2025-04-01")["logged_kcal"])

    def test_date_resolves_in_user_timezone(self):
        moment = datetime(2025, 4, 2, 2, 30, tzinfo=timezone.utc)
        self.assertEqual(local_date("America/Chicago", moment), "2025-04-01")
        self.assertEqual(local_date("Europe/London", moment), "2025-04-02")
        with self.assertRaises(ValueError):
            daily_summary([], [], {}, "2025-02-30")

    def test_review_two_week_windows(self):
        days = [dict(date=f"2025-04-{i:02}", weight_lb=162 if i <= 7 else 161,
                     food_log_complete=True) for i in range(1, 15)]
        rows = [food(f"day-{i}", date=f"2025-04-{i:02}", quantity=200,
                     basis_kcal=1000, basis_protein_g=75) for i in range(1, 15)]
        result = two_week_review(rows, days, {"tracked_metrics":"weight,calories,protein"}, "2025-04-14")
        self.assertEqual(result["week_1"]["avg_weight_lb"], 162)
        self.assertEqual(result["week_2"]["avg_weight_lb"], 161)
        self.assertEqual(result["weight_change_lb"], -1)
        self.assertEqual(result["week_1"]["avg_kcal"], 2000)
        self.assertTrue(result["enough_data"])
        self.assertNotIn("new_target", result)

    def test_review_does_not_invent_missed_weigh_ins(self):
        result = two_week_review([], [dict(date="2025-04-14", weight_lb=162)], {"tracked_metrics":"weight,calories"}, "2025-04-14")
        self.assertEqual(result["week_2"]["weigh_ins"], 1)
        self.assertIsNone(result["weight_change_lb"])
        self.assertIsNone(result["week_2"]["avg_kcal"])
        self.assertFalse(result["enough_data"])

    def test_grocery_groups_only_matching_ingredients_and_units(self):
        ingredients = [
            dict(meal_id="a", meal_name="A", ingredient="Spinach", quantity=100, unit="g"),
            dict(meal_id="b", meal_name="B", ingredient="spinach", quantity=50, unit="g"),
            dict(meal_id="b", meal_name="B", ingredient="spinach", quantity=1, unit="cup"),
        ]
        result = grocery_list(ingredients, {"a": 2, "b": 1})
        self.assertEqual({(r["ingredient"].lower(), r["unit"]): r["quantity"] for r in result},
                         {("spinach", "g"): 250, ("spinach", "cup"): 1})
        with self.assertRaises(ValueError):
            grocery_list(ingredients, {"missing": 1})

    def test_protein_only_and_food_only_without_calories(self):
        row = food(basis_kcal=None, basis_fiber_g=None)
        self.assertEqual(validate_food(row), (None, 30.0, None))
        day = [dict(date="2025-04-01", weight_lb=162, food_log_complete=True)]
        out = daily_summary([row], day, {"tracked_metrics":"protein", "protein_target_g":100}, "2025-04-01")
        self.assertIsNone(out["logged_kcal"])
        self.assertIsNone(out["weight_lb"])
        self.assertEqual(out["remaining_protein_g"], 70)
        self.assertTrue(out["complete"])
        qualitative = food(status="record_only", quantity=None, basis_kcal=None, basis_protein_g=None, source="")
        out = daily_summary([qualitative], day, {"tracked_metrics":"food"}, "2025-04-01")
        self.assertEqual(out["record_only_count"], 1)
        self.assertIsNone(out["logged_kcal"])
        self.assertTrue(out["complete"])
        review = two_week_review([row], day, {"tracked_metrics":"food"}, "2025-04-14")
        self.assertNotIn("weight_change_lb", review)
        self.assertNotIn("avg_kcal", review["week_1"])

    def test_missing_selected_nutrient_is_not_zero(self):
        row = food(basis_kcal=None)
        out = daily_summary([row, food("known")], [dict(date="2025-04-01", food_log_complete=True)],
                            {"tracked_metrics":"calories,protein"}, "2025-04-01")
        self.assertEqual(out["logged_kcal"], 300)
        self.assertEqual(out["kcal_unknown_count"], 1)
        self.assertFalse(out["complete"])
        self.assertTrue(out["remaining_is_provisional"])

    def test_saved_meal_scaling_reuses_event_ids(self):
        item = food()
        item.update(meal_id="meal-a", ingredient_id="ingredient-a", ingredient="Example food")
        entries = expand_meal([item], "meal-a", 2, "2025-04-01", "event-1")
        self.assertEqual(entries[0]["quantity"], 300)
        self.assertEqual(validate_food(entries[0]), (600, 60, 9))
        self.assertEqual(entries, expand_meal([item], "meal-a", 2, "2025-04-01", "event-1"))

    def test_measured_mixed_batch_fraction_preserves_sources_and_notes(self):
        # The user approved one full, evenly mixed 2,000 g batch as the
        # recipe's defined serving. The actual weighed serving is 400 g.
        a = food(quantity=1500, notes="Measured homogeneous finished yield 2000 g; no unaccounted waste")
        a.update(meal_id="batch", ingredient_id="a", ingredient="Example raw ingredient A")
        b = food(quantity=500, basis_kcal=80, basis_protein_g=3, notes=a["notes"])
        b.update(meal_id="batch", ingredient_id="b", ingredient="Example raw ingredient B")
        entries = expand_meal([a, b], "batch", 400 / 2000, "2025-04-01", "event-mixed")
        self.assertEqual([r["quantity"] for r in entries], [300, 100])
        nutrients = [validate_food(r) for r in entries]
        self.assertEqual(tuple(map(sum, zip(*nutrients))), (680, 63, 12))
        self.assertTrue(all(r["source"] == "Fictional label" for r in entries))
        self.assertTrue(all("finished yield 2000 g" in r["notes"] for r in entries))

    def test_optional_challenge_never_auto_passes_and_only_counts_plain_water(self):
        self.assertIsNone(challenge_summary({"water_ml":4000}, {}))
        settings = {"challenge_preset":"75-hard"}
        first = challenge_summary({"water_ml":4000}, settings)
        self.assertIsNone(first["checklist"]["plain_water_rule"])
        self.assertEqual(first["status"], "unknown")
        d = dict(plain_water_ml=3785.411784, workout_1_min=45, workout_2_min=45,
                 workout_1_outdoors=True, workouts_continuous=True, workouts_separated_3h=True,
                 reading_pages=10, reading_qualifies=True, progress_photo_done=True,
                 diet_followed=True, no_alcohol=True, no_cheat_meals=True)
        self.assertEqual(challenge_summary(d, settings)["status"], "unknown")
        d["challenge_day_attestation"] = "complete"
        self.assertEqual(challenge_summary(d, settings)["status"], "recorded_complete")
        d["workouts_separated_3h"] = None
        self.assertEqual(challenge_summary(d, settings)["status"], "needs_review")
        d["challenge_day_attestation"] = "not_completed"
        self.assertEqual(challenge_summary(d, settings)["status"], "recorded_not_completed")

    def test_grocery_unknown_amount_is_not_zero(self):
        entries = [dict(meal_id="meal", ingredient="Carrots", unit="g", quantity=None)]
        self.assertEqual(grocery_list(entries, {"meal":1}),
                         [{"ingredient":"Carrots", "unit":"g", "quantity":None, "unknown_count":1}])

    def test_sheet_missing_counts_require_numeric_cell_results(self):
        formulas = load_schema()["tables"]["Days"]["formulas"]
        # Live Sheets revealed COUNTIFS("<>") includes formula-generated
        # empty strings, including entirely missing nutrients. Count only
        # numeric effective results; true zero remains a number.
        for col in ("R", "V", "W", "X"):
            self.assertIn("SUMPRODUCT", formulas[col])
            self.assertIn("ISNUMBER", formulas[col])
            self.assertNotIn('"<>"', formulas[col])

    def test_schema_food_and_day_formula_columns_are_defined(self):
        schema = load_schema()
        self.assertEqual(set(schema["tables"]), {"Settings", "Food", "Days", "Meals"})
        self.assertEqual(schema["tables"]["Food"]["headers"][13:16], ["kcal", "protein_g", "fiber_g"])
        self.assertEqual(set(schema["tables"]["Food"]["formulas"]), {"N", "O", "P"})
        self.assertEqual(schema["tables"]["Days"]["headers"][14:22],
                         ["logged_rows", "pending_count", "estimated_count", "invalid_food_count",
                          "logged_kcal", "logged_protein_g", "known_fiber_g", "fiber_unknown_count"])
        for sheet in ("Food", "Days"):
            for formula in schema["tables"][sheet]["formulas"].values():
                self.assertTrue(formula.format(row=2).startswith("="))

if __name__ == "__main__":
    unittest.main()
