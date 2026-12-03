import numpy as np
import pytest

from config import Config
from models import acc, idm
from platoon import Platoon
from simulation import simulate


def test_all_arrangements_and_counts():
    all_cases = Platoon.all_arrangements(4)
    assert len(all_cases) == len({p.followers for p in all_cases}) == 16
    assert [len(Platoon.with_counts(4-n, n)) for n in range(5)] == [1, 4, 6, 4, 1]
    with pytest.raises(ValueError):
        Platoon(('idm', 'bad'))
    with pytest.raises(ValueError):
        Platoon.with_counts(-1, 2)


@pytest.mark.parametrize('model', ['idm', 'acc'])
def test_homogeneous_platoon_matches_existing(model):
    old = simulate(model)
    new = simulate(Platoon((model,) * 4))
    np.testing.assert_allclose(old.position, new.position)
    np.testing.assert_allclose(old.speed, new.speed)


def test_mixed_models_and_snapshot_order():
    c = Config()
    platoon = Platoon(('idm', 'acc', 'idm', 'acc'))
    result = simulate(platoon, c)
    reverse = simulate(platoon, c, order=[4, 3, 2, 1])
    np.testing.assert_allclose(result.position, reverse.position)
    assert result.raw_acceleration[0, 1] == pytest.approx(idm.acceleration(32, 20, 20, c))
    assert result.raw_acceleration[0, 2] == pytest.approx(acc.acceleration(32, 20, 20, c))
    with pytest.raises(ValueError, match='follower models'):
        simulate(Platoon(('idm',)), c)


def test_acc_headway_override_does_not_change_idm():
    from dataclasses import replace
    c = Config()
    changed = replace(c, acc_headway=0.8)
    assert idm.acceleration(32, 20, 20, changed) == idm.acceleration(32, 20, 20, c)
    assert acc.acceleration(32, 20, 20, changed) != acc.acceleration(32, 20, 20, c)
