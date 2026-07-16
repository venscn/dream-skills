"""Validate an AI video storyboard package."""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any


def _is_number(value: Any) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def _is_non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def validate_package(path: str | Path) -> list[str]:
    """Return every validation error found in the JSON package at *path*."""
    try:
        raw = Path(path).read_text(encoding="utf-8")
    except (OSError, TypeError, ValueError) as exc:
        return [f"cannot read package: {exc}"]

    try:
        package = json.loads(raw)
    except json.JSONDecodeError as exc:
        return [f"invalid JSON: {exc}"]

    if not isinstance(package, dict):
        return ["package must be a JSON object"]

    errors: list[str] = []
    project = package.get("project")
    capabilities = package.get("generator_capabilities")
    sound_strategy = package.get("sound_strategy")
    assets = package.get("assets")
    shots = package.get("shots")

    if not isinstance(project, dict):
        errors.append("project must be an object")
        project = {}
    if not isinstance(capabilities, dict):
        errors.append("generator_capabilities must be an object")
        capabilities = {}
    if not isinstance(sound_strategy, dict):
        errors.append("sound_strategy must be an object")
        sound_strategy = {}
    if not isinstance(assets, list):
        errors.append("assets must be an array")
        assets = []
    if not isinstance(shots, list):
        errors.append("shots must be an array")
        shots = []

    target_duration = project.get("target_duration_s")
    tolerance = project.get("duration_tolerance_s")
    maximum = capabilities.get("max_clip_duration_s")
    if not _is_number(target_duration):
        errors.append("project.target_duration_s must be a number")
    if not _is_number(tolerance):
        errors.append("project.duration_tolerance_s must be a number")
    if not _is_number(maximum):
        errors.append("generator_capabilities.max_clip_duration_s must be a number")

    sound_mode = sound_strategy.get("mode")
    allowed_sound_modes = {
        "audio-first",
        "clip-native",
        "hybrid",
        "reference-performance",
    }
    if sound_mode not in allowed_sound_modes:
        errors.append(
            "sound_strategy.mode must be one of: "
            + ", ".join(sorted(allowed_sound_modes))
        )
    timing_status = sound_strategy.get("timing_status")
    allowed_timing_statuses = {"provisional", "locked", "verified"}
    if timing_status not in allowed_timing_statuses:
        errors.append(
            "sound_strategy.timing_status must be one of: "
            + ", ".join(sorted(allowed_timing_statuses))
        )

    asset_ids: set[str] = set()
    for index, asset in enumerate(assets):
        if not isinstance(asset, dict):
            errors.append(f"assets[{index}] must be an object")
            continue
        asset_id = asset.get("id")
        if not _is_non_empty_string(asset_id):
            errors.append(f"assets[{index}].id must be a non-empty string")
        else:
            if asset_id in asset_ids:
                errors.append(f"assets[{index}].id is a duplicate asset id: {asset_id}")
            else:
                asset_ids.add(asset_id)
        for field in ("type", "status", "version"):
            if not _is_non_empty_string(asset.get(field)):
                errors.append(
                    f"assets[{index}].{field} must be a non-empty string"
                )

    global_buses = sound_strategy.get("global_buses")
    if not isinstance(global_buses, list):
        errors.append("sound_strategy.global_buses must be an array")
    else:
        for index, bus_id in enumerate(global_buses):
            bus_path = f"sound_strategy.global_buses[{index}]"
            if not isinstance(bus_id, str):
                errors.append(f"{bus_path} must be a string")
            elif bus_id not in asset_ids:
                errors.append(f"{bus_path} references unknown asset {bus_id}")

    total_duration = 0.0
    durations_valid = True
    shot_ids: set[str] = set()
    previous_edit_in: float | None = None
    previous_edit_in_path: str | None = None
    for index, shot in enumerate(shots):
        prefix = f"shots[{index}]"
        if not isinstance(shot, dict):
            errors.append(f"{prefix} must be an object")
            durations_valid = False
            continue

        shot_id = shot.get("id")
        if not _is_non_empty_string(shot_id):
            errors.append(f"{prefix}.id must be a non-empty string")
        elif shot_id in shot_ids:
            errors.append(f"{prefix}.id is a duplicate shot id: {shot_id}")
        else:
            shot_ids.add(shot_id)

        duration = shot.get("duration_s")
        if not _is_number(duration):
            errors.append(f"{prefix}.duration_s must be a number")
            durations_valid = False
        elif duration <= 0:
            errors.append(f"{prefix}.duration_s must be positive")
            durations_valid = False
        else:
            total_duration += float(duration)
            if _is_number(maximum) and duration > maximum:
                errors.append(
                    f"{prefix}.duration_s exceeds max_clip_duration_s ({maximum})"
                )

        references = shot.get("asset_refs")
        if not isinstance(references, list):
            errors.append(f"{prefix}.asset_refs must be an array")
        else:
            for reference in references:
                if not isinstance(reference, str):
                    errors.append(f"{prefix}.asset_refs entries must be strings")
                elif reference not in asset_ids:
                    errors.append(f"{prefix} references unknown asset {reference}")

        if not _is_non_empty_string(shot.get("story_function")):
            errors.append(f"{prefix}.story_function must be a non-empty string")

        continuity_lock = shot.get("continuity_lock")
        if not isinstance(continuity_lock, dict) or not continuity_lock:
            errors.append(f"{prefix}.continuity_lock must be a non-empty object")

        if "start_state" not in shot:
            errors.append(f"{prefix} is missing start_state")
        elif not isinstance(shot["start_state"], dict) or not shot["start_state"]:
            errors.append(f"{prefix}.start_state must be a non-empty object")
        if "end_state" not in shot:
            errors.append(f"{prefix} is missing end_state")
        elif not isinstance(shot["end_state"], dict) or not shot["end_state"]:
            errors.append(f"{prefix}.end_state must be a non-empty object")

        generation = shot.get("generation")
        if not isinstance(generation, dict):
            errors.append(f"{prefix}.generation must be an object")
            generation = {}
        for field in ("strategy", "image_prompt", "video_prompt"):
            if not _is_non_empty_string(generation.get(field)):
                errors.append(
                    f"{prefix}.generation.{field} must be a non-empty string"
                )
        negative_constraints = generation.get("negative_constraints")
        if not isinstance(negative_constraints, list):
            errors.append(
                f"{prefix}.generation.negative_constraints must be an array"
            )

        audio = shot.get("audio")
        if not isinstance(audio, dict):
            errors.append(f"{prefix}.audio must be an object")
            audio = {}
        layers = audio.get("layers")
        if not isinstance(layers, list) or not layers:
            errors.append(f"{prefix}.audio.layers must be a non-empty array")
            layers = []

        allowed_layer_statuses = {"temp", "candidate", "approved", "locked"}
        allowed_cross_cuts = {"none", "j-cut", "l-cut", "bridge"}
        for layer_index, layer in enumerate(layers):
            layer_prefix = f"{prefix}.audio.layers[{layer_index}]"
            if not isinstance(layer, dict):
                errors.append(f"{layer_prefix} must be an object")
                continue

            kind = layer.get("kind")
            if not _is_non_empty_string(kind):
                errors.append(f"{layer_prefix}.kind must be a non-empty string")

            asset_ref = layer.get("asset_ref")
            if asset_ref is not None and not isinstance(asset_ref, str):
                errors.append(f"{layer_prefix}.asset_ref must be a string or null")
            elif asset_ref is None:
                if kind != "silence":
                    errors.append(
                        f"{layer_prefix}.asset_ref may be null only when "
                        f"{layer_prefix}.kind is silence"
                    )
            else:
                if asset_ref not in asset_ids:
                    errors.append(
                        f"{layer_prefix}.asset_ref references unknown asset "
                        f"{asset_ref}"
                    )
                if not isinstance(references, list) or asset_ref not in references:
                    errors.append(
                        f"{layer_prefix}.asset_ref {asset_ref} must also appear in "
                        f"{prefix}.asset_refs"
                    )

            layer_status = layer.get("status")
            if layer_status not in allowed_layer_statuses:
                errors.append(
                    f"{layer_prefix}.status must be one of: "
                    + ", ".join(sorted(allowed_layer_statuses))
                )

            timeline_in = layer.get("timeline_in")
            timeline_out = layer.get("timeline_out")
            if not _is_number(timeline_in):
                errors.append(f"{layer_prefix}.timeline_in must be a number")
            if not _is_number(timeline_out):
                errors.append(f"{layer_prefix}.timeline_out must be a number")
            if (
                _is_number(timeline_in)
                and _is_number(timeline_out)
                and timeline_out <= timeline_in
            ):
                errors.append(
                    f"{layer_prefix}.timeline_out must be greater than "
                    f"{layer_prefix}.timeline_in"
                )

            cross_cut = layer.get("cross_cut")
            if cross_cut not in allowed_cross_cuts:
                errors.append(
                    f"{layer_prefix}.cross_cut must be one of: "
                    + ", ".join(sorted(allowed_cross_cuts))
                )

        edit = shot.get("edit")
        if not isinstance(edit, dict):
            errors.append(f"{prefix}.edit must be an object")
            edit = {}
        for field in ("in", "out"):
            if not _is_number(edit.get(field)):
                errors.append(f"{prefix}.edit.{field} must be a number")
        if not _is_non_empty_string(edit.get("transition")):
            errors.append(f"{prefix}.edit.transition must be a non-empty string")

        edit_in = edit.get("in")
        edit_out = edit.get("out")
        if _is_number(edit_in):
            current_edit_in = float(edit_in)
            current_edit_in_path = f"{prefix}.edit.in"
            if previous_edit_in is not None and current_edit_in < previous_edit_in:
                errors.append(
                    f"{current_edit_in_path} must be greater than or equal to "
                    f"{previous_edit_in_path}"
                )
            previous_edit_in = current_edit_in
            previous_edit_in_path = current_edit_in_path

        if _is_number(edit_in) and _is_number(edit_out):
            if edit_out <= edit_in:
                errors.append(
                    f"{prefix}.edit.out must be greater than {prefix}.edit.in"
                )
            if _is_number(duration) and abs((edit_out - edit_in) - duration) > 1e-6:
                errors.append(
                    f"{prefix}.edit.out - {prefix}.edit.in must equal "
                    f"{prefix}.duration_s"
                )

        transition = edit.get("transition")
        if transition == "j_cut":
            matching_layers = [
                (layer_index, layer)
                for layer_index, layer in enumerate(layers)
                if isinstance(layer, dict) and layer.get("cross_cut") == "j-cut"
            ]
            if not matching_layers:
                errors.append(
                    f"{prefix}.edit.transition j_cut requires an audio layer "
                    "with cross_cut j-cut"
                )
            elif _is_number(edit_in) and not any(
                _is_number(layer.get("timeline_in"))
                and _is_number(layer.get("timeline_out"))
                and layer["timeline_in"] < edit_in < layer["timeline_out"]
                for _, layer in matching_layers
            ):
                layer_index = matching_layers[0][0]
                errors.append(
                    f"{prefix}.audio.layers[{layer_index}].timeline_in and "
                    f"{prefix}.audio.layers[{layer_index}].timeline_out must "
                    f"cross {prefix}.edit.in boundary for j-cut"
                )
        elif transition == "l_cut":
            matching_layers = [
                (layer_index, layer)
                for layer_index, layer in enumerate(layers)
                if isinstance(layer, dict) and layer.get("cross_cut") == "l-cut"
            ]
            if not matching_layers:
                errors.append(
                    f"{prefix}.edit.transition l_cut requires an audio layer "
                    "with cross_cut l-cut"
                )
            elif _is_number(edit_out) and not any(
                _is_number(layer.get("timeline_in"))
                and _is_number(layer.get("timeline_out"))
                and layer["timeline_in"] < edit_out < layer["timeline_out"]
                for _, layer in matching_layers
            ):
                layer_index = matching_layers[0][0]
                errors.append(
                    f"{prefix}.audio.layers[{layer_index}].timeline_in and "
                    f"{prefix}.audio.layers[{layer_index}].timeline_out must "
                    f"cross {prefix}.edit.out boundary for l-cut"
                )

        handoff = shot.get("handoff")
        if not isinstance(handoff, dict):
            errors.append(f"{prefix}.handoff must be an object")
            handoff = {}
        inherits_path = f"{prefix}.handoff.inherits_from"
        if "inherits_from" not in handoff:
            errors.append(f"{inherits_path} is required")
        elif index == 0:
            if handoff["inherits_from"] is not None:
                errors.append(f"{inherits_path} must be null for the first shot")
        else:
            previous_shot = shots[index - 1]
            previous_shot_id = (
                previous_shot.get("id") if isinstance(previous_shot, dict) else None
            )
            if handoff["inherits_from"] != previous_shot_id:
                errors.append(
                    f"{inherits_path} must equal previous shot id {previous_shot_id}"
                )
        if not isinstance(handoff.get("changes_from_previous"), list):
            errors.append(
                f"{prefix}.handoff.changes_from_previous must be an array"
            )

    if (
        durations_valid
        and _is_number(target_duration)
        and _is_number(tolerance)
        and abs(total_duration - target_duration) > tolerance
    ):
        errors.append(
            "total shot duration is outside project.duration_tolerance_s "
            f"({total_duration:g}s vs {target_duration:g}s)"
        )

    return errors


def main(argv: list[str] | None = None) -> int:
    args = sys.argv[1:] if argv is None else argv
    if len(args) != 1:
        print("usage: python validate_storyboard_package.py package.json")
        return 1

    errors = validate_package(args[0])
    if errors:
        for error in errors:
            print(error)
        return 1

    print("PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
