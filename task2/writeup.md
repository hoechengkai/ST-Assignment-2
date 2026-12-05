# Task 2

## Predicate Decomposition

The decision block has three predicates:

- P1: `departure_ready and safe_speed and not emergency and safe_weather and acceptable_traffic`
- P2: `departure_ready and safe_speed and not emergency and (acceptable_traffic or traffic_override) and (safe_weather or weather_override)`
- P3: `emergency and priority_status`

The raw boolean input clauses are `runway_clear`, `deicing_complete`, `emergency` and `priority_status`. The numeric inputs contribute threshold clauses: `plane_speed < 140`, `wind_speed <= 35`, `visibility >= 800` and `airport_traffic <= 5`. The derived clauses are `departure_ready`, `safe_speed`, `safe_weather`, `acceptable_traffic`, `traffic_override` and `weather_override`.

No clause is redundant. Each clause independently affects the outcome of at least one predicate. The repeated `departure_ready`, `safe_speed` and `not emergency` terms across P1 and P2 are shared requirements that both paths must satisfy rather than duplicate clauses within a single predicate.

Some clause combinations are infeasible. `safe_weather` and `not safe_weather` cannot both hold at the same time, so `weather_override` being true while `safe_weather` is also true is only possible when `priority_status` is true and weather is actually safe, in which case the override evaluates to false and has no effect. `acceptable_traffic` and `airport_traffic > 8` cannot both hold. `emergency` and `not emergency` cannot both hold. Because P1 and P2 both require `not emergency`, they cannot evaluate to true at the same time as P3.

## Predicate Coverage

The test suite has one true case and one false case for each of the three if-condition predicates. Because the function evaluates predicates in order and later paths can still permit takeoff, a false predicate does not always produce a denied decision.

| Test | Predicate result | Input values and reason |
| --- | --- | --- |
| `test_p1_true` | P1 true | All defaults: both departure inputs true, speed 100, no emergency, wind 10, visibility 1000 and traffic 3. |
| `test_p1_false` | P1 false | Speed is 140 and emergency plus priority are true. P1 fails on speed and the emergency clause. P3 then permits takeoff. |
| `test_p2_true` | P2 true | Traffic is 6 and priority is true. The traffic override satisfies the traffic group while weather remains safe. |
| `test_p2_false` | P2 false | Traffic is 9, beyond the priority override limit of 8. P1 and P3 are also false so takeoff is denied. |
| `test_p3_true` | P3 true | Emergency and priority are both true. |
| `test_p3_false` | P3 false | Emergency is true and priority is false. No predicate permits takeoff so it is denied. |

## Clause Coverage

The five selected clauses are runway clearance, deicing completion, plane speed, wind speed and airport traffic. These were chosen because each one appears directly in a predicate condition and has an independently observable effect on the takeoff decision when all other inputs are held at safe defaults.

Runway clearance and deicing completion were chosen because together they form `departure_ready`, which is the first requirement in both P1 and P2. Either one alone can block takeoff regardless of all other conditions. Plane speed was chosen because it is a hard safety threshold present in both P1 and P2 with no override path available. Wind speed was chosen because it is one of two independent components of `safe_weather` and can make weather unsafe on its own. Airport traffic was chosen because it governs standard spacing in P1 and sits at the boundary of the override mechanism in P2.

The remaining clauses were excluded for the following reasons. Visibility was excluded because wind speed already exercises the `safe_weather` derived clause and adding visibility would produce a redundant exercise of the same path. Emergency and priority status are exercised indirectly through the predicate coverage tests where their interaction with P3 is explicitly tested.

Each test pair changes one clause while holding all other inputs at safe defaults. Boundary values are used to show inclusive and exclusive thresholds precisely.

| Test pair | True case | False case | What it checks |
| --- | --- | --- | --- |
| Runway clearance | `test_runway_clear_true` | `test_runway_clear_false` | Runway clearance is a required part of departure readiness. |
| Deicing completion | `test_deicing_complete_true` | `test_deicing_complete_false` | Deicing completion is the other required part of departure readiness. |
| Plane speed | `test_plane_speed_safe` | `test_plane_speed_unsafe` | Speed 139.9 is safe and speed 140.0 is not. |
| Wind speed | `test_wind_speed_safe` | `test_wind_speed_unsafe` | Wind 35.0 is safe and wind 35.1 is not. |
| Airport traffic | `test_airport_traffic_acceptable` | `test_airport_traffic_unacceptable` | Traffic 5 is acceptable and traffic 6 is not without priority. |

## Subsumption

Clause coverage does not subsume predicate coverage. Toggling one raw clause while holding all others at safe defaults does not guarantee that each compound predicate is forced to both true and false across the test suite.

For example, the wind speed clause tests set wind to 35.0 and 35.1 with all other defaults unchanged. In the true case P1 evaluates to true. In the false case P1 evaluates to false and takeoff is denied. However P2 and P3 are never independently driven to both true and false by these two tests alone. The predicate coverage tests are therefore necessary to explicitly construct inputs that force each full predicate to each outcome. Clause coverage and predicate coverage serve different goals and neither set of tests alone achieves what the other does.