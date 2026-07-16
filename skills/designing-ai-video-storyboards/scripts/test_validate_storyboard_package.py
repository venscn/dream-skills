import copy
import json
import tempfile
import unittest
from pathlib import Path

from validate_storyboard_package import validate_package


class ValidateStoryboardPackageTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.package_path = Path(self.temp_dir.name) / "storyboard-package.json"
        self.valid_package = {
            "project": {
                "target_duration_s": 10,
                "duration_tolerance_s": 0.5,
            },
            "generator_capabilities": {
                "max_clip_duration_s": 6,
            },
            "sound_strategy": {
                "mode": "hybrid",
                "timing_status": "locked",
                "global_buses": [
                    "audio.ambience.rooftop",
                    "audio.voice.hero",
                ],
            },
            "assets": [
                {
                    "id": "character.hero",
                    "type": "character",
                    "status": "approved",
                    "version": "v1",
                },
                {
                    "id": "location.rooftop",
                    "type": "location",
                    "status": "approved",
                    "version": "v1",
                },
                {
                    "id": "audio.ambience.rooftop",
                    "type": "audio",
                    "status": "approved",
                    "version": "v1",
                },
                {
                    "id": "audio.voice.hero",
                    "type": "audio",
                    "status": "approved",
                    "version": "v1",
                },
            ],
            "shots": [
                {
                    "id": "shot.001",
                    "duration_s": 5,
                    "story_function": "establish the hero and threat",
                    "continuity_lock": {"hero_position": "left"},
                    "asset_refs": [
                        "character.hero",
                        "location.rooftop",
                        "audio.ambience.rooftop",
                        "audio.voice.hero",
                    ],
                    "start_state": {"hero_position": "left"},
                    "end_state": {"hero_position": "center"},
                    "generation": {
                        "strategy": "image_to_video",
                        "image_prompt": "Hero on a stormy rooftop",
                        "video_prompt": "The hero steps toward frame center",
                        "negative_constraints": ["no costume changes"],
                    },
                    "audio": {
                        "layers": [
                            {
                                "kind": "ambience",
                                "asset_ref": "audio.ambience.rooftop",
                                "status": "approved",
                                "timeline_in": 0,
                                "timeline_out": 5,
                                "cross_cut": "none",
                            },
                            {
                                "kind": "voice",
                                "asset_ref": "audio.voice.hero",
                                "status": "locked",
                                "timeline_in": 1,
                                "timeline_out": 4,
                                "cross_cut": "none",
                            },
                        ],
                    },
                    "edit": {
                        "in": 0,
                        "out": 5,
                        "transition": "hard_cut",
                    },
                    "handoff": {
                        "inherits_from": None,
                        "changes_from_previous": [],
                    },
                },
                {
                    "id": "shot.002",
                    "duration_s": 5,
                    "story_function": "advance the hero toward the confrontation",
                    "continuity_lock": {"hero_position": "center"},
                    "asset_refs": [
                        "character.hero",
                        "location.rooftop",
                        "audio.ambience.rooftop",
                        "audio.voice.hero",
                    ],
                    "start_state": {"hero_position": "center"},
                    "end_state": {"hero_position": "right"},
                    "generation": {
                        "strategy": "image_to_video",
                        "image_prompt": "Hero crossing the stormy rooftop",
                        "video_prompt": "The hero moves from center to frame right",
                        "negative_constraints": ["no costume changes"],
                    },
                    "audio": {
                        "layers": [
                            {
                                "kind": "ambience",
                                "asset_ref": "audio.ambience.rooftop",
                                "status": "approved",
                                "timeline_in": 5,
                                "timeline_out": 10,
                                "cross_cut": "none",
                            },
                            {
                                "kind": "voice",
                                "asset_ref": "audio.voice.hero",
                                "status": "candidate",
                                "timeline_in": 6,
                                "timeline_out": 9,
                                "cross_cut": "none",
                            },
                        ],
                    },
                    "edit": {
                        "in": 5,
                        "out": 10,
                        "transition": "cut_to_black",
                    },
                    "handoff": {
                        "inherits_from": "shot.001",
                        "changes_from_previous": [],
                    },
                },
            ],
        }

    def write_package(self, package):
        self.package_path.write_text(
            json.dumps(package, ensure_ascii=False), encoding="utf-8"
        )
        return self.package_path

    def test_valid_package_passes(self):
        errors = validate_package(self.write_package(self.valid_package))

        self.assertEqual([], errors)

    def test_shot_exceeding_generator_maximum_fails(self):
        package = copy.deepcopy(self.valid_package)
        package["shots"][0]["duration_s"] = 6.5

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("max_clip_duration_s" in error for error in errors))

    def test_unknown_asset_reference_fails(self):
        package = copy.deepcopy(self.valid_package)
        package["shots"][0]["asset_refs"].append("prop.unknown")

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("prop.unknown" in error for error in errors))

    def test_missing_start_or_end_state_fails(self):
        package = copy.deepcopy(self.valid_package)
        del package["shots"][0]["start_state"]
        del package["shots"][1]["end_state"]

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("start_state" in error for error in errors))
        self.assertTrue(any("end_state" in error for error in errors))

    def test_total_shot_duration_outside_project_tolerance_fails(self):
        package = copy.deepcopy(self.valid_package)
        package["shots"][1]["duration_s"] = 4

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("duration_tolerance_s" in error for error in errors))

    def test_missing_sound_strategy_fails(self):
        package = copy.deepcopy(self.valid_package)
        del package["sound_strategy"]

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("sound_strategy" in error for error in errors))

    def test_asset_missing_production_fields_fails(self):
        package = copy.deepcopy(self.valid_package)
        for field in ("type", "status", "version"):
            del package["assets"][0][field]

        errors = validate_package(self.write_package(package))

        for field_path in (
            "assets[0].type",
            "assets[0].status",
            "assets[0].version",
        ):
            self.assertTrue(any(field_path in error for error in errors))

    def test_shot_missing_production_fields_fails(self):
        package = copy.deepcopy(self.valid_package)
        shot = package["shots"][0]
        del shot["story_function"]
        del shot["continuity_lock"]
        for field in (
            "strategy",
            "image_prompt",
            "video_prompt",
            "negative_constraints",
        ):
            del shot["generation"][field]
        del shot["audio"]["layers"]
        for field in ("in", "out", "transition"):
            del shot["edit"][field]

        errors = validate_package(self.write_package(package))

        for field_path in (
            "shots[0].story_function",
            "shots[0].continuity_lock",
            "shots[0].generation.strategy",
            "shots[0].generation.image_prompt",
            "shots[0].generation.video_prompt",
            "shots[0].generation.negative_constraints",
            "shots[0].audio.layers",
            "shots[0].edit.in",
            "shots[0].edit.out",
            "shots[0].edit.transition",
        ):
            self.assertTrue(any(field_path in error for error in errors))

    def test_duplicate_ids_and_non_positive_duration_fail(self):
        with self.subTest(rule="duplicate asset id"):
            package = copy.deepcopy(self.valid_package)
            package["assets"][1]["id"] = package["assets"][0]["id"]

            errors = validate_package(self.write_package(package))

            self.assertTrue(any("duplicate asset id" in error for error in errors))

        with self.subTest(rule="duplicate shot id"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["id"] = package["shots"][0]["id"]

            errors = validate_package(self.write_package(package))

            self.assertTrue(any("duplicate shot id" in error for error in errors))

        with self.subTest(rule="zero duration"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["duration_s"] = 0

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].duration_s" in error and "positive" in error
                    for error in errors
                )
            )

        with self.subTest(rule="negative duration"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["duration_s"] = -1

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].duration_s" in error and "positive" in error
                    for error in errors
                )
            )

    def test_empty_continuity_and_state_objects_fail(self):
        for field_name in ("continuity_lock", "start_state", "end_state"):
            with self.subTest(field=field_name):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0][field_name] = {}

                errors = validate_package(self.write_package(package))

                field_path = f"shots[0].{field_name}"
                self.assertTrue(any(field_path in error for error in errors))

    def test_empty_audio_layers_fails(self):
        package = copy.deepcopy(self.valid_package)
        package["shots"][0]["audio"]["layers"] = []

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("shots[0].audio.layers" in error for error in errors))

    def test_edit_out_must_be_greater_than_edit_in(self):
        for rule, edit_out in (("equal", 0), ("earlier", -1)):
            with self.subTest(rule=rule):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0]["edit"]["out"] = edit_out

                errors = validate_package(self.write_package(package))

                self.assertTrue(
                    any(
                        "shots[0].edit.out" in error
                        and "shots[0].edit.in" in error
                        and "must be greater than" in error
                        for error in errors
                    )
                )

    def test_edit_span_must_match_shot_duration(self):
        for rule, edit_out in (("shorter", 4), ("longer", 6)):
            with self.subTest(rule=rule):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0]["edit"]["out"] = edit_out

                errors = validate_package(self.write_package(package))

                self.assertTrue(
                    any(
                        "shots[0].edit.out" in error
                        and "shots[0].edit.in" in error
                        and "shots[0].duration_s" in error
                        for error in errors
                    )
                )

    def test_shot_edit_in_values_must_be_non_decreasing(self):
        package = copy.deepcopy(self.valid_package)
        package["shots"][0]["edit"]["in"] = 5
        package["shots"][0]["edit"]["out"] = 10
        package["shots"][1]["edit"]["in"] = 4
        package["shots"][1]["edit"]["out"] = 9

        errors = validate_package(self.write_package(package))

        self.assertTrue(any("shots[1].edit.in" in error for error in errors))

    def test_sound_timing_status_is_required_and_valid(self):
        with self.subTest(rule="missing"):
            package = copy.deepcopy(self.valid_package)
            del package["sound_strategy"]["timing_status"]

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any("sound_strategy.timing_status" in error for error in errors)
            )

        with self.subTest(rule="invalid"):
            package = copy.deepcopy(self.valid_package)
            package["sound_strategy"]["timing_status"] = "draft"

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any("sound_strategy.timing_status" in error for error in errors)
            )

    def test_global_buses_cannot_reference_unknown_assets(self):
        package = copy.deepcopy(self.valid_package)
        package["sound_strategy"]["global_buses"].append("audio.missing")

        errors = validate_package(self.write_package(package))

        self.assertTrue(
            any(
                "sound_strategy.global_buses[2]" in error
                and "audio.missing" in error
                for error in errors
            )
        )

    def test_audio_layer_contract_and_references_are_validated(self):
        for field_name in (
            "kind",
            "asset_ref",
            "status",
            "timeline_in",
            "timeline_out",
            "cross_cut",
        ):
            with self.subTest(rule="missing field", field=field_name):
                package = copy.deepcopy(self.valid_package)
                del package["shots"][0]["audio"]["layers"][0][field_name]

                errors = validate_package(self.write_package(package))

                field_path = f"shots[0].audio.layers[0].{field_name}"
                self.assertTrue(any(field_path in error for error in errors))

        for field_name, invalid_value in (
            ("kind", ""),
            ("status", "draft"),
            ("cross_cut", "overlap"),
        ):
            with self.subTest(rule="invalid field", field=field_name):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0]["audio"]["layers"][0][field_name] = (
                    invalid_value
                )

                errors = validate_package(self.write_package(package))

                field_path = f"shots[0].audio.layers[0].{field_name}"
                self.assertTrue(any(field_path in error for error in errors))

        with self.subTest(rule="non-silence null asset"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["audio"]["layers"][0]["asset_ref"] = None

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].audio.layers[0].asset_ref" in error
                    for error in errors
                )
            )

        with self.subTest(rule="silence may have null asset"):
            package = copy.deepcopy(self.valid_package)
            layer = package["shots"][0]["audio"]["layers"][0]
            layer["kind"] = "silence"
            layer["asset_ref"] = None

            errors = validate_package(self.write_package(package))

            self.assertEqual([], errors)

        with self.subTest(rule="unknown asset"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["audio"]["layers"][0][
                "asset_ref"
            ] = "audio.missing"
            package["shots"][0]["asset_refs"].append("audio.missing")

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].audio.layers[0].asset_ref" in error
                    and "audio.missing" in error
                    for error in errors
                )
            )

        with self.subTest(rule="asset not referenced by shot"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["asset_refs"].remove("audio.ambience.rooftop")

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].audio.layers[0].asset_ref" in error
                    and "audio.ambience.rooftop" in error
                    for error in errors
                )
            )

        for field_name in ("timeline_in", "timeline_out"):
            with self.subTest(rule="non-number timeline", field=field_name):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0]["audio"]["layers"][0][field_name] = "now"

                errors = validate_package(self.write_package(package))

                field_path = f"shots[0].audio.layers[0].{field_name}"
                self.assertTrue(any(field_path in error for error in errors))

        for rule, timeline_out in (("equal", 0), ("earlier", -1)):
            with self.subTest(rule=f"timeline out {rule}"):
                package = copy.deepcopy(self.valid_package)
                package["shots"][0]["audio"]["layers"][0][
                    "timeline_out"
                ] = timeline_out

                errors = validate_package(self.write_package(package))

                self.assertTrue(
                    any(
                        "shots[0].audio.layers[0].timeline_out" in error
                        and "shots[0].audio.layers[0].timeline_in" in error
                        for error in errors
                    )
                )

    def test_j_and_l_cut_transitions_require_real_matching_cross_cuts(self):
        for transition, shot_index, expected_cross_cut in (
            ("j_cut", 1, "j-cut"),
            ("l_cut", 0, "l-cut"),
        ):
            with self.subTest(transition=transition, rule="missing matching layer"):
                package = copy.deepcopy(self.valid_package)
                package["shots"][shot_index]["edit"]["transition"] = transition

                errors = validate_package(self.write_package(package))

                transition_path = f"shots[{shot_index}].edit.transition"
                self.assertTrue(
                    any(
                        transition_path in error and expected_cross_cut in error
                        for error in errors
                    )
                )

        with self.subTest(transition="j_cut", rule="does not cross edit in"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["edit"]["transition"] = "j_cut"
            package["shots"][1]["audio"]["layers"][0]["cross_cut"] = "j-cut"
            package["shots"][1]["audio"]["layers"][0]["timeline_in"] = 5

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[1].audio.layers[0].timeline_in" in error
                    and "shots[1].edit.in" in error
                    for error in errors
                )
            )

        with self.subTest(transition="l_cut", rule="does not cross edit out"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["edit"]["transition"] = "l_cut"
            package["shots"][0]["audio"]["layers"][0]["cross_cut"] = "l-cut"
            package["shots"][0]["audio"]["layers"][0]["timeline_out"] = 5

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].audio.layers[0].timeline_out" in error
                    and "shots[0].edit.out" in error
                    for error in errors
                )
            )

    def test_handoff_contract_is_validated(self):
        with self.subTest(rule="missing handoff"):
            package = copy.deepcopy(self.valid_package)
            del package["shots"][0]["handoff"]

            errors = validate_package(self.write_package(package))

            self.assertTrue(any("shots[0].handoff" in error for error in errors))

        with self.subTest(rule="first shot inherits from another shot"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["handoff"]["inherits_from"] = "shot.000"

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].handoff.inherits_from" in error for error in errors
                )
            )

        with self.subTest(rule="wrong previous shot id"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["handoff"]["inherits_from"] = "shot.000"

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[1].handoff.inherits_from" in error
                    and "shot.001" in error
                    for error in errors
                )
            )

        with self.subTest(rule="changes are not an array"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["handoff"]["changes_from_previous"] = "position"

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[1].handoff.changes_from_previous" in error
                    for error in errors
                )
            )

    def test_j_and_l_cut_layers_must_straddle_the_edit_boundary(self):
        with self.subTest(transition="j_cut", rule="entirely before boundary"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["edit"]["transition"] = "j_cut"
            layer = package["shots"][1]["audio"]["layers"][0]
            layer["cross_cut"] = "j-cut"
            layer["timeline_in"] = 3
            layer["timeline_out"] = 5

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[1].audio.layers[0].timeline_in" in error
                    and "shots[1].audio.layers[0].timeline_out" in error
                    and "shots[1].edit.in" in error
                    and "cross" in error
                    and "boundary" in error
                    for error in errors
                )
            )

        with self.subTest(transition="l_cut", rule="entirely after boundary"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["edit"]["transition"] = "l_cut"
            layer = package["shots"][0]["audio"]["layers"][0]
            layer["cross_cut"] = "l-cut"
            layer["timeline_in"] = 5
            layer["timeline_out"] = 6

            errors = validate_package(self.write_package(package))

            self.assertTrue(
                any(
                    "shots[0].audio.layers[0].timeline_in" in error
                    and "shots[0].audio.layers[0].timeline_out" in error
                    and "shots[0].edit.out" in error
                    and "cross" in error
                    and "boundary" in error
                    for error in errors
                )
            )

        with self.subTest(transition="j_cut", rule="straddles boundary"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][1]["edit"]["transition"] = "j_cut"
            layer = package["shots"][1]["audio"]["layers"][0]
            layer["cross_cut"] = "j-cut"
            layer["timeline_in"] = 4
            layer["timeline_out"] = 6

            errors = validate_package(self.write_package(package))

            self.assertEqual([], errors)

        with self.subTest(transition="l_cut", rule="straddles boundary"):
            package = copy.deepcopy(self.valid_package)
            package["shots"][0]["edit"]["transition"] = "l_cut"
            layer = package["shots"][0]["audio"]["layers"][0]
            layer["cross_cut"] = "l-cut"
            layer["timeline_in"] = 4
            layer["timeline_out"] = 6

            errors = validate_package(self.write_package(package))

            self.assertEqual([], errors)


if __name__ == "__main__":
    unittest.main()
