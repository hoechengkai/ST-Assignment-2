import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from arlanda import takeoff_permitted


def takeoff(**overrides):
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


# Predicate coverage
# P1 is true when every standard takeoff condition is safe.
def test_p1_true():
    assert takeoff() == "Takeoff Permitted"


# P1 is false when speed fails, even though emergency priority permits takeoff.
def test_p1_false():
    assert takeoff(plane_speed=140.0, emergency=True, priority_status=True) == "Takeoff Permitted"


# P2 is true when a priority traffic override covers traffic above five.
def test_p2_true():
    assert takeoff(airport_traffic=6, priority_status=True) == "Takeoff Permitted"


# P2 is false when traffic is above the override limit.
def test_p2_false():
    assert takeoff(airport_traffic=9, priority_status=True) == "Takeoff Denied"


# P3 is true when an emergency has priority clearance.
def test_p3_true():
    assert takeoff(emergency=True, priority_status=True) == "Takeoff Permitted"


# P3 is false when an emergency has no priority clearance.
def test_p3_false():
    assert takeoff(emergency=True, priority_status=False) == "Takeoff Denied"


# Runway clearance is one part of departure readiness and can independently block takeoff.
def test_runway_clear_true():
    assert takeoff(runway_clear=True) == "Takeoff Permitted"


def test_runway_clear_false():
    assert takeoff(runway_clear=False) == "Takeoff Denied"


# Deicing completion is the other required part of departure readiness.
def test_deicing_complete_true():
    assert takeoff(deicing_complete=True) == "Takeoff Permitted"


def test_deicing_complete_false():
    assert takeoff(deicing_complete=False) == "Takeoff Denied"


# Speed is a direct safety threshold used by both standard departure paths.
def test_plane_speed_safe():
    assert takeoff(plane_speed=139.9) == "Takeoff Permitted"


def test_plane_speed_unsafe():
    assert takeoff(plane_speed=140.0) == "Takeoff Denied"


# Wind is one part of safe weather and can make weather unsafe by itself.
def test_wind_speed_safe():
    assert takeoff(wind_speed=35.0) == "Takeoff Permitted"


def test_wind_speed_unsafe():
    assert takeoff(wind_speed=35.1) == "Takeoff Denied"


# Traffic determines whether standard spacing is acceptable.
def test_airport_traffic_acceptable():
    assert takeoff(airport_traffic=5) == "Takeoff Permitted"


def test_airport_traffic_unacceptable():
    assert takeoff(airport_traffic=6) == "Takeoff Denied"