"""Tests for task 1: prime path coverage of ``takeoff_permitted``.

Each test drives the function along exactly one of the five prime paths
identified in ``writeup.md`` (see the CFG in ``cfg.md``):

    PP1  N0 N1 C1 C2 C3 C4 C5 N2 N6 N7   all standard conditions safe
    PP2  N0 N1 C1 C2 C6 C7 N4 N6 N7      unsafe speed, emergency + priority
    PP3  N0 N1 C1 C6 C7 N5 N6 N7         runway not clear -> denied
    PP4  N0 N1 C1 C2 C3 C4 C6 N3 N6 N7   unsafe weather, priority override
    PP5  N0 N1 C1 C2 C3 C4 C5 C6 N3 N6 N7  heavy traffic, priority override
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from arlanda import takeoff_permitted


def takeoff(**overrides):
    """Call takeoff_permitted with safe defaults, then apply overrides."""
    values = {
        "runway_clear": True,
        "deicing_complete": True,
        "plane_speed": 100.0,
        "emergency": False,
        "wind_speed": 10.0,
        "visibility": 1000.0,
        "airport_traffic": 3,
        "priority_status": False,
    }
    values.update(overrides)
    return takeoff_permitted(**values)


# PP1: every clause check (C1-C5) passes -> P1 body N2.
def test_pp1_all_safe():
    assert takeoff() == "Takeoff Permitted"


# PP2: safe_speed fails at C2; P2 also fails; P3 (emergency+priority) -> N4.
def test_pp2_speed_unsafe_emergency():
    assert takeoff(plane_speed=140.0, emergency=True,
                   priority_status=True) == "Takeoff Permitted"


# PP3: departure_ready fails at C1; P2 and P3 fail -> else body N5.
def test_pp3_runway_not_clear():
    assert takeoff(runway_clear=False) == "Takeoff Denied"


# PP4: safe_weather fails at C4; weather_override makes P2 true -> N3.
def test_pp4_weather_override():
    assert takeoff(wind_speed=36.0, priority_status=True) == "Takeoff Permitted"


# PP5: acceptable_traffic fails at C5; traffic_override makes P2 true -> N3.
def test_pp5_traffic_override():
    assert takeoff(airport_traffic=6, priority_status=True) == "Takeoff Permitted"