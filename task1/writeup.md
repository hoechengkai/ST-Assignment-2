# Task 1: Paths of computation

**Function studied:** `takeoff_permitted`
The full graph definition is given in Section 1 below;
the actual graph is in `cfg.png`.

## 1. Control Flow Graph (CFG)

The CFG for `takeoff_permitted` is a DAG with 15 nodes:

`N0` (entry) → `N1` (computation of the derived predicates) → `C1`–`C5`
(clause-level checks of P1: *departure_ready*, *safe_speed*, *not
emergency*, *safe_weather*, *acceptable_traffic*) → `N2` (P1 body, takeoff
permitted) or, on any false clause, to `C6` (P2, the priority-override
predicate) → `N3` (P2 body, takeoff permitted with overrides) or `C7` (P3,
emergency-and-priority) → `N4` (P3 body, emergency clearance) or `N5`
(denied body), then `N6` (*print*) and `N7` (*return*).

P1 is expanded into five single-clause decision nodes since Python
evaluates `and` by short circuit, so each conjunct is
a separate runtime branch, and because the assignment instructions are to
treat derived predicates as compositions of clauses (`departure_ready` is
`runway_clear` **and** `deicing_complete`). 
P2 and P3 are kept as single decision nodes for readability. 
With this scope the CFG contains 16 prime paths (all simple paths from entry to exit); 
below we identify 5 of them.

### 1.1 Nodes

| Node | Type | Meaning |
|---|---|---|
| N0 | start | Function entry. |
| N1 | plain | Compute derived predicates (`departure_ready`, `safe_speed`, `safe_weather`, `acceptable_traffic`, `traffic_override`, `weather_override`). |
| C1 | decision | `departure_ready` (i.e. `runway_clear and deicing_complete`)? |
| C2 | decision | `safe_speed` (`plane_speed < 140`)? |
| C3 | decision | `not emergency`? |
| C4 | decision | `safe_weather` (`wind_speed <= 35` and `visibility >= 800`)? |
| C5 | decision | `acceptable_traffic` (`airport_traffic <= 5`)? |
| N2 | plain | **P1 body**: `decision = "Takeoff Permitted"`, `reason = "All conditions met for takeoff."` |
| C6 | decision | P2: `departure_ready and safe_speed and not emergency and (acceptable_traffic or traffic_override) and (safe_weather or weather_override)`? |
| N3 | plain | **P2 body**: `decision = "Takeoff Permitted"`, `reason = "Takeoff permitted with priority overrides."` |
| C7 | decision | P3: `emergency and priority_status`? |
| N4 | plain | **P3 body**: `decision = "Takeoff Permitted"`, `reason = "Emergency departure with priority clearance."` |
| N5 | plain | **Else body**: `decision = "Takeoff Denied"`, `reason = "Conditions not met for safe takeoff."` |
| N6 | plain | `print(f"Debug info: {reason}")`. |
| N7 | exit | `return decision`. |

## 2. Prime paths

A prime path is a simple path that is not a proper subpath of any other
simple path. Because the CFG is acyclic, these are exactly the maximal
start-to-exit simple paths. The following five prime paths were chosen —
together they drive the function through all three *Permitted* bodies
(`N2`, `N3`, `N4`) and the *Denied* body (`N5`):

| ID | Prime path | Reached body / scenario |
|---|---|---|
| PP1 | N0 N1 C1 C2 C3 C4 C5 N2 N6 N7 | N2 — all standard conditions safe |
| PP2 | N0 N1 C1 C2 C6 C7 N4 N6 N7 | N4 — unsafe speed but emergency + priority clearance |
| PP3 | N0 N1 C1 C6 C7 N5 N6 N7 | N5 — runway not clear, nothing else saves it |
| PP4 | N0 N1 C1 C2 C3 C4 C6 N3 N6 N7 | N3 — unsafe weather with priority weather override |
| PP5 | N0 N1 C1 C2 C3 C4 C5 C6 N3 N6 N7 | N3 — excessive traffic with priority traffic override |

All five are executable with real inputs; the remaining 11 prime
paths are the other combinations of *which* clause of P1 fails, several of
which funnel into the same bodies already represented here.

### 2.1 The five selected prime paths

- **PP1 — the fully safe departure: `N0 N1 C1 C2 C3 C4 C5 N2 N6 N7`.**
  All five clause checks of P1 (`C1`–`C5`) evaluate to *true* and the first
  branch (`N2`, "all conditions met") is taken. It is realized by inputs
  where every condition is safe.

- **PP2 — unsafe speed saved by emergency clearance: `N0 N1 C1 C2 C6 C7 N4 N6 N7`.**
  `C1` is *true* but `C2` is *false* (the plane is already at/above the
  takeoff speed limit), so P1 fails and control reaches `C6`. P2 also fails
  because it likewise requires a safe speed and a non-emergency; then P3 is
  checked at `C7` and succeeds because `emergency` **and** `priority_status`
  hold, so body `N4` ("emergency departure") is reached.

- **PP3 — fully denied departure: `N0 N1 C1 C6 C7 N5 N6 N7`.**
  The very first clause check `C1` is *false* (the runway is not clear /
  de-icing is incomplete), so `departure_ready` fails and P1 is false. P2
  fails too, because `departure_ready` is also one of its conjuncts. P3 is
  false as well (no emergency), so the else body `N5` ("denied") is reached.

- **PP4 — unsafe weather rescued by the priority weather override: `N0 N1 C1 C2 C3 C4 C6 N3 N6 N7`.**
  `C1`, `C2`, `C3` are *true*; `C4` is *false* (wind or visibility makes
  `safe_weather` false), so P1 fails. At `C6`, P2 turns out *true*: all its
  mandatory conjuncts hold and the weather group `safe_weather or
  weather_override` is satisfied by `weather_override`
  (`priority_status and not safe_weather`). Body `N3` ("priority overrides")
  is reached.

- **PP5 — excessive traffic rescued by the priority traffic override: `N0 N1 C1 C2 C3 C4 C5 C6 N3 N6 N7`.**
  `C1`–`C4` are *true*; `C5` is *false* (airport traffic above the standard
  limit), so P1 fails. At `C6`, P2 is *true* because the traffic group
  `acceptable_traffic or traffic_override` is satisfied by `traffic_override`
  (`priority_status and airport_traffic <= max + 3`). Body `N3` ("priority
  overrides") is reached.

PP4 and PP5 both end at body `N3`, but they are **different prime paths**:
they fail at different clause checks (`C4` vs `C5`) and therefore traverse
different node sequences. Each is covered by its own test in Section 3.

## 3. Test suite

Five test cases cover the five prime paths. Tests use the default "all
safe" inputs and change only the inputs needed to force the target path.

| Test (file `test_task1.py`) | Inputs (relative to safe defaults) | Expected decision | Prime path covered |
| --- | --- | --- | --- |
| `test_pp1_all_safe` | defaults | `Takeoff Permitted` | PP1 |
| `test_pp2_speed_unsafe_emergency` | `plane_speed=140.0`, `emergency=True`, `priority_status=True` | `Takeoff Permitted` | PP2 |
| `test_pp3_runway_not_clear` | `runway_clear=False` | `Takeoff Denied` | PP3 |
| `test_pp4_weather_override` | `wind_speed=36.0`, `priority_status=True` | `Takeoff Permitted` | PP4 |
| `test_pp5_traffic_override` | `airport_traffic=6`, `priority_status=True` | `Takeoff Permitted` | PP5 |

## 4. Test case analysis

For every test below, the **test path is exactly equal to its target prime path**.
The CFG is a directed acyclic graph with a single entry and a single exit and no loops, so an execution
cannot leave a node and later return to it, nor leave the prime path and
rejoin it later at a different node. A sidetrip (leaving a node and
returning to the *same* node) and a detour (leaving the prime path by
sidestepping an edge and rejoining at a later node) both require a cycle in
the control flow, which does not exist here. Each tour is therefore **exact 
(neither sidetrips nor detours)**.

**Test 1 — `test_pp1_all_safe`, tours PP1.**
With all safe defaults, every clause check passes: `C1` (runway clear and
de-icing complete), `C2` (speed 100 < 140), `C3` (not an emergency),
`C4` (wind 10 ≤ 35 and visibility 1000 ≥ 800), `C5` (traffic 3 ≤ 5). P1 is
true, so the path is `N0 N1 C1 C2 C3 C4 C5 N2 N6 N7`; the first branch is
taken and the result is `Takeoff Permitted`. No deviation from PP1 occurs.

**Test 2 — `test_pp2_speed_unsafe_emergency`, tours PP2.**
A plane already at 140 knots is not at safe speed, so `C2` fails. The path
continues to `C6` (P2), but P2 *also* requires a safe speed and a non
emergency; with `plane_speed=140` and `emergency=True` it is false. P3 is
then checked at `C7`: `emergency=True` and `priority_status=True` make P3
true, so the path reaches `N4` and returns `Takeoff Permitted` with the
*Emergency departure* reason. Exactly PP2 is executed.

**Test 3 — `test_pp3_runway_not_clear`, tours PP3.**
`runway_clear=False` makes `departure_ready` false, so the very first
clause check `C1` fails. P2 is also false because `departure_ready` is a
conjunct of P2 as well, so `C6` falls through to `C7`. P3 is false
(`emergency=False`), so the else body `N5` runs and takeoff is denied.
The test path is exactly PP3.

**Test 4 — `test_pp4_weather_override`, tours PP4.**
`C1`, `C2` and `C3` pass; `C4` fails because `wind_speed=36.0 > 35`, so
`safe_weather` is false and P1 is false. At `C6`, P2 is evaluated:
`departure_ready`, `safe_speed`, `not emergency` hold; the traffic group
holds (traffic 3 ≤ 5); the weather group holds because
`safe_weather or weather_override` is true — `weather_override` is
`priority_status and not safe_weather`, which is true. P2 is true, so the
path goes to `N3` and returns `Takeoff Permitted` with the *priority
overrides* reason. No other clause is visited, exactly PP4.

**Test 5 — `test_pp5_traffic_override`, tours PP5.**
`C1`–`C4` pass; `C5` fails because `airport_traffic=6 > 5`, so P1 is false.
At `C6`, P2 is true: everything else holds and the traffic group
`acceptable_traffic or traffic_override` is true because `traffic_override`
is `priority_status and airport_traffic <= 8`, which holds for traffic 6.
The path terminates at `N3` with the *priority overrides* reason — exactly PP5.
