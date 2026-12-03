import numpy as np
import pytest
from config import Config
from models import acc, idm
from simulation import simulate


def test_model_signs():
    c = Config()
    assert acc.acceleration(20, 20, 20, c) < 0
    assert acc.acceleration(32, 20, 21, c) > 0
    assert idm.acceleration(20, 20, 20, c) < idm.acceleration(40, 20, 20, c)
    assert idm.acceleration(30, 20, 15, c) < idm.acceleration(30, 20, 20, c)


@pytest.mark.parametrize("model", ["idm", "acc"])
def test_snapshot_and_bounds(model):
    result = simulate(model)
    reverse = simulate(model, order=[4, 3, 2, 1])
    np.testing.assert_allclose(result.position, reverse.position)
    assert np.all(result.speed >= 0)
    assert np.nanmin(result.acceleration) >= -6
    assert np.nanmax(result.acceleration) <= 2
    assert result.position[0, 0] - result.position[0, 1] - 5 == 32


def test_collision_between_steps():
    # Fast follower cannot brake sufficiently before reaching the leader.
    c = Config(initial_gap=0.001, dt=0.1, max_braking=0.0)
    result = simulate("idm", c)
    assert result.collision_time is not None
    assert result.collision_pairs
    assert result.position[-1, 0] - result.position[-1, 1] - c.vehicle_length == pytest.approx(0, abs=1e-8)
