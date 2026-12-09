# Task 4: Integration testing

## 4.1 Integration design

For the order I would do the same as a passenger would, so first going through security, then the transition until they reach their gate, then boarding and lastly takeoff. For the implementation strategy I would do an incremental strategy that follows how a passenger flows. The reason for this is that you want to integrate one unit at a time, and also takeoff doesn't really depend on anything the passenger can impact so that is why it is done last. Since `transition` is in the current `arlanda.py` file a literal stub the first integration would be between `est_security_clearance_time` and `board_passenger`, the transition is in between them but since it is a stub it doesn't impact anything. And then integrate `takeoff_permitted` in the end, it shares no data and only depends on the plane and the weather. The driver is pytests that provides the inputs for the functions `est_security_clearance_time`, `board_passenger` and `takeoff_permitted`. The driver could also be a function such as `passenger_trip()`. The stub is already created in the `arlanda.py` file, the `transition` function. You could also have a stub for `takeoff_permitted` while you are integrating `est_security_clearance_time` and `board_passenger`.

## 4.2 Integration testing

Since the different functions do not call each other the actual test function has to act as the driver. The driver in this case will first determine a time left until takeoff, and then run the security time estimation function, afterward it will check with that subtracted from the original time, if that time is enough to board the plane, we also use the stub of transition here, but it can actually be skipped since nothing actually calls it.

## 4.3 Implementation change

Transition was implemented as `transition(distance_m, walking_speed_m_per_min, terminal_change, reduced_mobility, shopping, eating)`. With walking speed first being checked if it is not 0 or negative and afterwards the distance is divided by the walking_speed to get the amount of minutes if you just walk without stopping. Then we have 4 booleans that if true add to the total amount of time spent during the transition. I created an integration test that is in the exact same structure as the two previous ones but instead of using the `transition_stub()` function it calls the real transition with some input. I also created a test that checks whether the function transition raises the `ValueError` if the speed is 0.

## 4.4 Regression testing

After implementing the transition, the test suite was re-ran and compared to the previous run there are now 2 more tests and they also pass. The first two tests are unchanged and a reason for that is because they still use the `transition_stub` which returns 0.0. So I think the tests should be updated, because now I could have thought that everything was fine and worked as it should, but the first two tests do not integrate with transition for real.

## Test reports

### Step 4.2 (`report_4_2.txt`)

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- /Users/vidar/Documents/Coding/Skolan/SoftwareTesting/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/vidar/Documents/Coding/Skolan/SoftwareTesting/labs/lab2/ST-Assignment-2
plugins: platformdirs-4.14.8, cov-7.1.0, xdist-3.8.0, mock-3.17.0
collecting ... collected 2 items

task4/test_task4.py::test_favorable_scenario PASSED                      [ 50%]
task4/test_task4.py::test_security_delay PASSED                          [100%]

============================== 2 passed in 0.02s ===============================
```

### Steps 4.3 and 4.4 (`report_4_3.txt`)

```text
============================= test session starts ==============================
platform darwin -- Python 3.14.10, pytest-9.2.0, pluggy-1.7.0 -- /Users/vidar/Documents/Coding/Skolan/SoftwareTesting/.venv/bin/python
cachedir: .pytest_cache
rootdir: /Users/vidar/Documents/Coding/Skolan/SoftwareTesting/labs/lab2/ST-Assignment-2
plugins: platformdirs-4.14.8, cov-7.1.0, xdist-3.8.0, mock-3.17.0
collecting ... collected 4 items

task4/test_task4.py::test_favorable_scenario PASSED                      [ 25%]
task4/test_task4.py::test_security_delay PASSED                          [ 50%]
task4/test_task4.py::test_integration_with_transition PASSED             [ 75%]
task4/test_task4.py::test_transition_reject_non_positive PASSED          [100%]

============================== 4 passed in 0.01s ===============================
```
