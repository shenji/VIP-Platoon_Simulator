import numpy as np
import pytest

from config import Config
from models.leader import acceleration, integrate, simulate_leader


def test_kinematics_and_stopping():
    assert integrate(100, 20, -2, 0.1) == pytest.approx((101.99, 19.8))
    assert integrate(0, 1, -2, 1) == pytest.approx((0.25, 0))
    assert integrate(0.25, 0, -2, 1) == pytest.approx((0.25, 0))


@pytest.mark.parametrize("dt", [0.1, 0.05])
def test_leader_profile(dt):
    trace = simulate_leader(Config(dt=dt))
    for t, speed in [(0, 20), (10, 20), (14, 12), (24, 12), (28, 20), (60, 20)]:
        assert trace["speed"][round(t / dt)] == pytest.approx(speed)
    assert np.all(np.diff(trace["position"]) >= 0)
    assert np.all(trace["speed"] >= 0)


def test_boundaries_and_grid_validation():
    assert [acceleration(t) for t in (9.9, 10, 14, 24, 28)] == [0, -2, 0, 2, 0]
    with pytest.raises(ValueError, match="align"):
        simulate_leader(Config(dt=0.3))


def test_stronger_braking_profile():
    trace = simulate_leader(Config(leader_braking=3))
    assert trace['speed'][140] == pytest.approx(8)
    assert trace['speed'][240] == pytest.approx(8)
    assert trace['speed'][300] == pytest.approx(20)


def test_leader_analytic_positions():
    trace = simulate_leader()
    for t, x in [(10, 200), (14, 264), (24, 384), (28, 448), (60, 1088)]:
        assert trace['position'][round(t * 10)] == pytest.approx(x)
