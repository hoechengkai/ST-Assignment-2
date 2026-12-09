def takeoff_permitted(
        runway_clear: bool,
        deicing_complete: bool,
        plane_speed: float,
        emergency: bool,
        wind_speed: float,
        visibility: float,
        airport_traffic: int,
        priority_status: bool,
) -> str:
    """
    Determines whether a plane can take off safely based on multiple
    conditions.

    :param runway_clear: Boolean, whether the departure runway is clear.
    :param deicing_complete: Boolean, whether required de-icing is
        complete.
    :param plane_speed: Float, current speed of the plane in knots.
    :param emergency: Boolean, whether the plane is in an emergency.
    :param wind_speed: Float, current wind speed in knots.
    :param visibility: Float, visibility in meters.
    :param airport_traffic: Integer, current number of planes in the
        airport's departure/airspace queue.
    :param priority_status: Boolean, whether the plane has priority
        clearance.

    :return: String, the takeoff decision in
        { "Takeoff Permitted", "Takeoff Denied" }.
    """
    # Thresholds
    # Maximum allowed speed prior to takeoff
    max_takeoff_speed = 140
    # Maximum wind speed for safe takeoff in knots
    max_wind_speed = 35
    # Minimum visibility for safe takeoff in meters
    min_visibility = 800
    # Maximum allowable traffic for standard takeoff spacing
    max_air_traffic = 5

    # derived conditions
    departure_ready = runway_clear and deicing_complete
    safe_speed = plane_speed < max_takeoff_speed
    safe_weather = (wind_speed <= max_wind_speed and
                    visibility >= min_visibility)
    acceptable_traffic = airport_traffic <= max_air_traffic
    traffic_override = (priority_status and
                        airport_traffic <= max_air_traffic + 3)
    weather_override = priority_status and not safe_weather

    # decision-making
    if (departure_ready and safe_speed and not emergency and
            safe_weather and acceptable_traffic):
        decision = "Takeoff Permitted"
        reason = "All conditions met for takeoff."
    elif (departure_ready and safe_speed and not emergency and
          (acceptable_traffic or traffic_override) and
          (safe_weather or weather_override)):
        decision = "Takeoff Permitted"
        reason = "Takeoff permitted with priority overrides."
    elif emergency and priority_status:
        decision = "Takeoff Permitted"
        reason = "Emergency departure with priority clearance."
    else:
        decision = "Takeoff Denied"
        reason = "Conditions not met for safe takeoff."

    print(f"Debug info: {reason}")
    return decision


def est_security_clearance_time(
        fast_track: bool,
        has_laptop: bool,
        n_carry_ons: int,
        n_fast_lanes: int,
        n_lanes: int,
        n_staff: int,
        peak_hour: bool,
        queue_length: int,
        randomly_selected: bool,
        security_alert: bool,
) -> float:
    """
    Determine how long it takes for a passenger to get through the
    security control.

    :param fast_track: Boolean, does passenger have Fast Track access.
    :param has_laptop: Boolean, whether the passenger is carrying a
        laptop.
    :param n_carry_ons: Integer, number of carry-on bags on passenger.
    :param n_fast_lanes: Integer, number of open Fast Track lanes.
    :param n_lanes: Integer, number of open standard lanes.
    :param n_staff: Integer, number of security officers on duty.
       An optimal number of officers speeds up the processing.
    :param peak_hour: Boolean, whether it is currently the peak hour.
    :param queue_length: Integer, number of other passengers waiting in
        the queue.
    :param randomly_selected: Boolean, True if the passenger is randomly
        selected for additional screening.
    :param security_alert: Boolean, True if there is an active
        heightened security alert is in effect.

    :return: Float, estimated security clearance time in minutes,
        or NaN (not a number) if the security control cannot operate.
    """

    # edge cases
    if queue_length < 0 or n_staff < 2 or n_lanes <= 0:
        return float('nan')

    # operable lanes depends on staff and lane availability
    num_fast = max(0, n_fast_lanes)
    max_operable = n_staff // 2
    norm_lanes = min(n_lanes, max_operable)
    fast_lanes = min(num_fast, max_operable - norm_lanes)
    lanes_tot = norm_lanes + fast_lanes
    if lanes_tot < 1:
        return float('nan')

    # an adequate number of staff gives smooth operation
    staff_ratio = n_staff / lanes_tot
    too_few = staff_ratio <= 4
    too_many = staff_ratio > 10
    staff_factor = 0.6 if too_few else 0.85 if too_many else 1.2
    lane_throughput = min(1.25, max(0.75, staff_ratio / 2.0))

    # clearance speed depends on lane and conditions
    can_fast_track = fast_track and num_fast and not security_alert
    if can_fast_track:
        if peak_hour and queue_length > 100:
            wait_min = 10.0 + min(5.0, queue_length * 0.02)
        elif peak_hour and queue_length > 10:
            wait_min = 3.0 + min(5.0, queue_length * 0.02)
        else:
            wait_min = 2.0 + min(2.0, queue_length * 0.02)
        wait_min /= lane_throughput
    else:
        base_rate = 2.5
        rate = n_lanes * base_rate * staff_factor * lane_throughput
        wait_min = queue_length / rate
        if (peak_hour and queue_length > 60) or security_alert:
            wait_min *= 1.4

    # some passengers will experience special screening
    if has_laptop and n_carry_ons > 0 and not can_fast_track:
        wait_min += 5.
        if n_carry_ons > 2:
            wait_min += 3. * (n_carry_ons // 3)
    if ((randomly_selected and not can_fast_track) or
            (security_alert and n_carry_ons >= 2)):
        wait_min += 3.

    return round(wait_min, 1)


def board_passenger(
        first_class: bool,
        gate_check: bool,
        has_capacity: bool,
        has_passport: bool,
        min_to_takeoff: float,
        n_carry_ons: int,
        need_passport: bool,
        overbooked: bool,
        randomly_denied: bool,
        seat_issue: bool,
        sold_out: bool,
        standby: bool,
) -> str:
    """
    Determine whether a passenger is able to complete boarding or is
     denied access to the plane.

    :param first_class: Boolean, True if the passenger has a first
        class ticket.
    :param gate_check: Boolean, True if excess carry-on luggage is
        checked at the gate.
    :param has_capacity: Boolean, True if spare seat capacity exists
        on the aircraft.
    :param has_passport: Boolean, True if the passenger has a valid
        passport on them.
    :param min_to_takeoff: Integer, minutes remaining before reported
        takeoff time.
    :param n_carry_ons: Integer,  number of carry-on bags on passenger.
    :param need_passport: Boolean, True if the flight is headed to a
        destination that requires a passport.
    :param overbooked: Boolean, True if the flight is overbooked.
    :param randomly_denied: Boolean, True if the passenger is selected
        for involuntary denied boarding.
    :param seat_issue: Boolean, True if there is a problem with the
        passenger's assigned seat.
    :param sold_out: Boolean, True if all seats on the flight are
        already sold.
    :param standby: Boolean, True if the passenger is traveling on
        standby.

    :return: String, the boarding outcome, in { "complete", "denied" }
        where complete means the passenger was allowed onto the plane.
    """
    min_limit = 45 if need_passport else 30
    on_time = min_to_takeoff >= min_limit
    ok_passport = not need_passport or has_passport
    ok_seat = not seat_issue or not sold_out
    ok_bags = (n_carry_ons <= 2 or (gate_check and (
            not sold_out or first_class)))
    ok_standby = not standby or has_capacity
    bumped = overbooked and randomly_denied and not first_class

    if (on_time and ok_passport and ok_seat and ok_bags and
            ok_standby and not bumped):
        return "complete"
    return "denied"


def transition(
        distance_m: float,
        walking_speed_m_per_min: float,
        terminal_change: bool,
        reduced_mobility: bool,
        shopping: bool,
        eating: bool,
) -> float:
    """
    Estimate how long it takes for a passenger to get from the security
    checkpoint to the departure gate.

    The base time is the walking time (distance divided by walking
    speed). Fixed extra times are then added for each condition that
    applies: changing terminal (+10 min), reduced mobility (+10 min),
    shopping (+20 min) and eating (+30 min).

    :param distance_m: Float, walking distance from the security
        checkpoint to the gate in meters.
    :param walking_speed_m_per_min: Float, the passengers walking speed
        in meters per minute. If 0, the function raises a value error.
    :param terminal_change: Boolean, True if the passenger must change
        terminal to reach the gate.
    :param reduced_mobility: Boolean, True if the passenger has reduced
        mobility and needs extra time.
    :param shopping: Boolean, True if the passenger stops to shop on the
        way to the gate.
    :param eating: Boolean, True if the passenger stops to eat on the
        way to the gate.

    :return: Float, estimated transition time in minutes.
    """

    time_spent = 0.0
    if walking_speed_m_per_min > 0.0:
        time_spent = distance_m/walking_speed_m_per_min
    else:
        raise ValueError("walking speed must be positive")
    
    if terminal_change:
        time_spent += 10.0
    if reduced_mobility:
        time_spent += 10.0
    if shopping:
        time_spent += 20.0
    if eating:
        time_spent += 30.0

    return time_spent


if __name__ == '__main__':
    print('Welcome to ARN')
