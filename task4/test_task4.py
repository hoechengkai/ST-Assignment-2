"""Tests for task 4."""

import os, sys, pytest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))
import arlanda


def transition_stub():
    return 0.0

def test_favorable_scenario():
    minutes_before_takeoff = 60
    esct = arlanda.est_security_clearance_time(
        fast_track = False,
        has_laptop = False,
        n_carry_ons = 1,
        n_fast_lanes = 0,
        n_lanes = 2,
        n_staff = 8,
        peak_hour = False,
        queue_length = 20,
        randomly_selected = False,
        security_alert = False,
    )

    assert(esct == 5.3)

    minutes_before_takeoff = minutes_before_takeoff - esct - transition_stub()
    result = arlanda.board_passenger(
        first_class = False,
        gate_check = False,
        has_capacity = True,
        has_passport = True,
        min_to_takeoff = minutes_before_takeoff,
        n_carry_ons = 1,
        need_passport = True,
        overbooked = False,
        randomly_denied = False,
        seat_issue = False,
        sold_out = False,
        standby = False,
    )
    assert(result == "complete")

def test_security_delay():
    minutes_before_takeoff = 60
    esct = arlanda.est_security_clearance_time(
        fast_track = False,
        has_laptop = True,
        n_carry_ons = 2,
        n_fast_lanes = 0,
        n_lanes = 1,
        n_staff = 8,
        peak_hour = False,
        queue_length = 30,
        randomly_selected = False,
        security_alert = True,
    )

    assert(esct == 19.2)

    minutes_before_takeoff = minutes_before_takeoff - esct - transition_stub()
    result = arlanda.board_passenger(
        first_class = False,
        gate_check = False,
        has_capacity = True,
        has_passport = True,
        min_to_takeoff = minutes_before_takeoff,
        n_carry_ons = 2,
        need_passport = True,
        overbooked = False,
        randomly_denied = False,
        seat_issue = False,
        sold_out = False,
        standby = False,
    )
    assert(result == "denied")


def test_integration_with_transition():
    minutes_before_takeoff = 120
    esct = arlanda.est_security_clearance_time(
        fast_track = False,
        has_laptop = True,
        n_carry_ons = 2,
        n_fast_lanes = 0,
        n_lanes = 1,
        n_staff = 8,
        peak_hour = False,
        queue_length = 30,
        randomly_selected = False,
        security_alert = True,
    )

    assert(esct == 19.2)

    transition_time = arlanda.transition(
        distance_m = 2000,
        walking_speed_m_per_min = 100,
        terminal_change = False,
        reduced_mobility = False,
        shopping = True,
        eating = True
    )

    assert(transition_time == 70.0)

    minutes_before_takeoff = minutes_before_takeoff - esct - transition_time
               

    result = arlanda.board_passenger(
        first_class = False,
        gate_check = False,
        has_capacity = True,
        has_passport = True,
        min_to_takeoff = minutes_before_takeoff,
        n_carry_ons = 2,
        need_passport = True,
        overbooked = False,
        randomly_denied = False,
        seat_issue = False,
        sold_out = False,
        standby = False,
    )
    assert(result == "denied")


def test_transition_reject_non_positive():
    with pytest.raises(ValueError):
        arlanda.transition(300, 0, False, False, False, False)

