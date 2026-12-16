#!/usr/bin/env python3
"""Tests for the 2 AM three-ingredient snack recipe entry.

Run: python3 -m pytest test_entry.py -v
(or: python3 test_entry.py — the __main__ block runs the same checks.)
"""

import hashlib
import os
import subprocess
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import main

RECIPE = (
    "Nutella-chip sandwich. Spread Nutella thick on white bread, lay a "
    "single layer of salty potato chips over it, top with a second slice "
    "and press down until you hear the crunch. Eat over the sink. Three "
    "ingredients: bread, Nutella, potato chips. No pan, no plate, nothing "
    "to wash."
)


def test_recipe_text_is_the_entry():
    assert main.build_recipe() == RECIPE


def test_length_within_gate():
    recipe = main.build_recipe()
    assert 1 <= len(recipe) <= 600
    assert len(recipe) == 278


def test_exactly_three_ingredients_named():
    assert len(main.INGREDIENTS) == 3
    recipe = main.build_recipe().lower()
    for ingredient in main.INGREDIENTS:
        assert ingredient.lower() in recipe
    assert "Three ingredients: bread, Nutella, potato chips." in main.build_recipe()


def test_no_control_characters_or_surrounding_whitespace():
    recipe = main.build_recipe()
    assert recipe.strip()
    assert recipe == recipe.strip()
    assert not any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in recipe)


def test_run_writes_entry_txt_and_stdout_matches():
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, MAKEFUN_OUTPUT_DIR=tmp)
        result = subprocess.run(
            [sys.executable, "main.py"],
            cwd=os.path.dirname(os.path.abspath(__file__)),
            env=env,
            capture_output=True,
            text=True,
            check=True,
        )
        assert result.stdout.strip() == RECIPE
        with open(os.path.join(tmp, "entry.txt"), encoding="utf-8") as handle:
            assert handle.read() == RECIPE


def test_two_runs_are_byte_identical():
    with tempfile.TemporaryDirectory() as tmp:
        hashes = []
        for run in range(2):
            outdir = os.path.join(tmp, f"run{run}")
            os.makedirs(outdir)
            env = dict(os.environ, MAKEFUN_OUTPUT_DIR=outdir)
            result = subprocess.run(
                [sys.executable, "main.py"],
                cwd=os.path.dirname(os.path.abspath(__file__)),
                env=env,
                capture_output=True,
                check=True,
            )
            hashes.append(hashlib.sha256(result.stdout).hexdigest())
            with open(os.path.join(outdir, "entry.txt"), "rb") as handle:
                assert handle.read().decode("utf-8") == RECIPE
        assert hashes[0] == hashes[1]


if __name__ == "__main__":
    checks = [
        test_recipe_text_is_the_entry,
        test_length_within_gate,
        test_exactly_three_ingredients_named,
        test_no_control_characters_or_surrounding_whitespace,
        test_run_writes_entry_txt_and_stdout_matches,
        test_two_runs_are_byte_identical,
    ]
    for check in checks:
        check()
        print(f"PASS {check.__name__}")
    print(f"{len(checks)} tests passed")
