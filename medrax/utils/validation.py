"""Boundary validation helpers for tool inputs/outputs (fail fast with clear messages).

Course mapping: preconditions and postconditions (W4), assertions / avoiding
debugging (W5), static checking (W2).
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping
from pathlib import Path

__all__ = [
    "ALLOWED_IMAGE_EXTENSIONS",
    "validate_image_path",
    "validate_bbox",
    "validate_probabilities",
]

ALLOWED_IMAGE_EXTENSIONS: tuple[str, ...] = (".jpg", ".jpeg", ".png")


def validate_image_path(
    path: str | Path, allowed: Iterable[str] = ALLOWED_IMAGE_EXTENSIONS
) -> Path:
    """Check that ``path`` names an existing image file of an allowed type.

    Requires: ``path`` is a str or Path.
    Ensures: returns the same location as a ``Path`` whose suffix (case-insensitive)
        is in ``allowed`` and which exists as a regular file.
    Raises:
        TypeError: ``path`` is neither str nor Path.
        ValueError: the path is blank or has a disallowed extension.
        FileNotFoundError: the file does not exist.
    """
    if not isinstance(path, (str, Path)):
        raise TypeError(f"image path must be str or Path, got {type(path).__name__}")
    if not str(path).strip():
        raise ValueError("image path is blank")
    p = Path(path)
    allowed_set = {e.lower() for e in allowed}
    if p.suffix.lower() not in allowed_set:
        raise ValueError(f"unsupported image type '{p.suffix}'; allowed: {sorted(allowed_set)}")
    if not p.is_file():
        raise FileNotFoundError(f"image not found: {p}")
    return p


def validate_bbox(
    box: tuple[float, float, float, float], width: float, height: float
) -> tuple[float, float, float, float]:
    """Check an ``(x_min, y_min, x_max, y_max)`` box lies inside a ``width x height`` image.

    Requires: ``width`` and ``height`` are > 0.
    Ensures: returns ``box`` unchanged when ``0 <= x_min < x_max <= width`` and
        ``0 <= y_min < y_max <= height`` (boundary values allowed, empty boxes rejected).
    Raises: ValueError for a malformed, empty, non-finite or out-of-bounds box.
    """
    if width <= 0 or height <= 0:
        raise ValueError("image size must be positive")
    if len(box) != 4 or not all(isinstance(v, (int, float)) and math.isfinite(v) for v in box):
        raise ValueError("box must be four finite numbers (x_min, y_min, x_max, y_max)")
    x0, y0, x1, y1 = box
    if not (0 <= x0 < x1 <= width and 0 <= y0 < y1 <= height):
        raise ValueError(f"box {box} is empty or outside the {width}x{height} image")
    return box


def validate_probabilities(scores: Mapping[str, float]) -> Mapping[str, float]:
    """Check classifier output: every value is a finite probability in [0, 1].

    Requires: ``scores`` is a Mapping name -> number.
    Ensures: returns ``scores`` unchanged when all values lie in ``[0, 1]`` (both ends allowed).
    Raises: ValueError naming the first offending entry.
    """
    for name, value in scores.items():
        if (
            not isinstance(value, (int, float))
            or not math.isfinite(value)
            or not 0.0 <= value <= 1.0
        ):
            raise ValueError(f"score for '{name}' is not a probability in [0, 1]: {value!r}")
    return scores
