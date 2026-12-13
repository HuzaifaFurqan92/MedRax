"""Partition + boundary tests for medrax.utils.validation (Week 2)."""
import math
from pathlib import Path

import pytest

from medrax.utils.validation import validate_bbox, validate_image_path, validate_probabilities


@pytest.fixture
def png(tmp_path):
    p = tmp_path / "x.PNG"; p.write_bytes(b"\x89PNG"); return p


def test_image_valid_partitions(png, tmp_path):
    assert validate_image_path(png) == png            # Path, uppercase extension
    assert validate_image_path(str(png)) == png       # str
    j = tmp_path / "a.jpeg"; j.write_bytes(b"x")
    assert validate_image_path(j) == j


@pytest.mark.parametrize("bad,exc", [(5, TypeError), (None, TypeError), ("", ValueError),
                                      ("   ", ValueError)])
def test_image_bad_types_and_blank(bad, exc):
    with pytest.raises(exc):
        validate_image_path(bad)


def test_image_bad_extension_and_missing(tmp_path):
    t = tmp_path / "n.txt"; t.write_text("hi")
    with pytest.raises(ValueError):
        validate_image_path(t)
    with pytest.raises(FileNotFoundError):
        validate_image_path(tmp_path / "ghost.png")
    with pytest.raises(FileNotFoundError):            # a directory with a valid suffix is not a file
        d = tmp_path / "dir.png"; d.mkdir(); validate_image_path(d)


@pytest.mark.parametrize("box", [(0, 0, 10, 10), (0, 0, 1, 1), (9, 9, 10, 10), (2.5, 3.5, 7.5, 8.5)])
def test_bbox_valid_including_boundaries(box):
    assert validate_bbox(box, 10, 10) == box


@pytest.mark.parametrize("box", [(-1, 0, 5, 5), (0, 0, 11, 5), (0, 0, 5, 11), (5, 0, 5, 5),
                                  (6, 0, 5, 5), (0, 5, 5, 5), (0, 0, 0, 0), (0, 0, 5), (0, 0, 5, 5, 5),
                                  (0, 0, math.nan, 5), (0, 0, math.inf, 5), ("a", 0, 5, 5)])
def test_bbox_invalid(box):
    with pytest.raises(ValueError):
        validate_bbox(box, 10, 10)  # type: ignore[arg-type]


@pytest.mark.parametrize("w,h", [(0, 10), (10, 0), (-1, 5)])
def test_bbox_bad_image_size(w, h):
    with pytest.raises(ValueError):
        validate_bbox((0, 0, 1, 1), w, h)


def test_probabilities_boundaries():
    ok = {"a": 0.0, "b": 1.0, "c": 0.5}
    assert validate_probabilities(ok) == ok
    assert validate_probabilities({}) == {}
    for bad in ({"a": -0.0001}, {"a": 1.0001}, {"a": math.nan}, {"a": "x"}):
        with pytest.raises(ValueError):
            validate_probabilities(bad)  # type: ignore[arg-type]
