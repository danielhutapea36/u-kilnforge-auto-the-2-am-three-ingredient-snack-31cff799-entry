#!/usr/bin/env python3
"""The 2 AM Three-Ingredient Snack Recipe — make.fun entry.

Writes one short recipe for a three-ingredient midnight snack to
/output/entry.txt. Deterministic by design: stdlib only, no network,
no randomness, no clock reads. Two runs produce byte-identical output.

The recipe: a Nutella-chip sandwich. Sweet hazelnut spread, salty
crunchy potato chips, soft white bread — the three flavours a
half-awake person actually craves at 2 AM, with no pan, no plate and
nothing to wash. The charm is the instruction to press the sandwich
down until you hear the crunch, and to eat it over the sink: the
whole snack is built and eaten in the time it takes the fridge light
to go off.
"""

import os

# The recipe is a single constant so the text stays visible in the
# code: the entry is the recipe itself, and nothing is assembled
# around it.
_RECIPE = (
    "Nutella-chip sandwich. Spread Nutella thick on white bread, lay a "
    "single layer of salty potato chips over it, top with a second slice "
    "and press down until you hear the crunch. Eat over the sink. Three "
    "ingredients: bread, Nutella, potato chips. No pan, no plate, nothing "
    "to wash."
)

MAX_ENTRY_CHARS = 600  # competition gate: 1 to 600 characters

INGREDIENTS = ("bread", "Nutella", "potato chips")


def build_recipe() -> str:
    """Return the recipe text to enter.

    The gate requires 1 to 600 characters of UTF-8 text that is not
    only white space, so fail loudly instead of writing a malformed
    file. The recipe must name exactly three ingredients: the judge
    weighs first whether the entry really is a three-ingredient
    2 AM snack, so the ingredient list is checked here, not left
    to the reader's eye.
    """
    recipe = _RECIPE
    if not recipe.strip():
        raise ValueError("recipe must not be only white space")
    if recipe != recipe.strip():
        raise ValueError("recipe must not start or end with white space")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in recipe):
        raise ValueError("recipe must not contain control characters")
    if len(INGREDIENTS) != 3:
        raise ValueError("recipe must use exactly three ingredients")
    for ingredient in INGREDIENTS:
        if ingredient.lower() not in recipe.lower():
            raise ValueError(f"ingredient {ingredient!r} missing from recipe")
    return recipe


def resolve_output_path() -> str:
    """Return the path of the file the recipe is written to.

    The kit sets MAKEFUN_OUTPUT_DIR for the run; when it is absent
    we fall back to the conventional ``/output`` directory so the
    program still behaves the same way when run by hand.
    """
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    return os.path.join(output_dir, "entry.txt")


def main() -> None:
    """Write the recipe to the output file, with no trailing newline.

    The gate requires 1 to 600 characters, so the recipe is validated
    here before it is written. After writing, the file is read back
    and its content re-checked, so a truncated or altered write fails
    loudly instead of shipping a bad entry. The recipe is also printed
    to stdout so a run's output is visible and its hash is stable.
    """
    recipe = build_recipe()
    if not 1 <= len(recipe) <= MAX_ENTRY_CHARS:
        raise ValueError("recipe must be 1 to 600 characters")
    output_path = resolve_output_path()
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    with open(output_path, "w", encoding="utf-8", newline="") as handle:
        handle.write(recipe)
    with open(output_path, "r", encoding="utf-8", newline="") as handle:
        written = handle.read()
    if written != recipe:
        raise ValueError("written recipe does not match the built recipe")
    if not 1 <= len(written) <= MAX_ENTRY_CHARS:
        raise ValueError("written recipe is outside 1 to 600 characters")
    print(recipe)


if __name__ == "__main__":
    main()
