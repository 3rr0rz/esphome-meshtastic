"""Parse decimal and degrees/minutes/seconds coordinates in ESPHome YAML."""

import math
import re

import esphome.config_validation as cv

_COORDINATE = re.compile(
    r"(?P<sign>[+-])?\s*(?P<degrees>\d+(?:\.\d+)?)\s*°?\s*"
    r"(?:(?P<minutes>\d+(?:\.\d+)?)\s*[′'])?\s*"
    r'(?:(?P<seconds>\d+(?:\.\d+)?)\s*[″"])?\s*'
    r"(?P<direction>[NESW])?",
    re.IGNORECASE,
)


def _parse_coordinate(value, directions):
    if not isinstance(value, str):
        number = cv.float_(value)
        if not math.isfinite(number):
            raise cv.Invalid("Coordinate must be finite")
        return number
    value = value.strip()
    match = _COORDINATE.fullmatch(value)
    if not match:
        raise cv.Invalid("Invalid coordinate format")
    sign = match["sign"]
    direction = (match["direction"] or "").upper()
    if direction and direction not in directions:
        raise cv.Invalid(f"Expected hemisphere {directions}")
    minutes = float(match["minutes"] or 0)
    seconds = float(match["seconds"] or 0)
    if minutes >= 60 or seconds >= 60 or (match["seconds"] and not match["minutes"]):
        raise cv.Invalid("Minutes and seconds must be below 60; seconds require minutes")
    negative = direction in ("S", "W") if direction else sign == "-"
    if direction and sign and (sign == "-") != negative:
        raise cv.Invalid("Coordinate sign conflicts with hemisphere")
    number = float(match["degrees"]) + minutes / 60 + seconds / 3600
    if not math.isfinite(number):
        raise cv.Invalid("Coordinate must be finite")
    return -number if negative else number


def parse_latitude(value):
    return _parse_coordinate(value, "NS")


def parse_longitude(value):
    return _parse_coordinate(value, "EW")
