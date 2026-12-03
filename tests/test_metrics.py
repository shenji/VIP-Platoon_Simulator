import numpy as np
import pytest
from config import Config
from metrics import summarize
from simulation import Result


def test_metrics_known_trace():
    c = Config(vehicles=2)
    result = Result(np.array([0., 1., 2.]), np.array([[0., -25.], [10., -15.], [20., -5.]]),
                    np.array([[10., 15.], [8., 11.], [10., 15.]]), np.zeros((3, 2)),
                    np.zeros((3, 2)), None, ())
    summary, rows = summarize(result, c)
    assert summary['min_gap_m'] == 20
    assert summary['min_ttc_s'] == 4
    assert summary['mean_follower_speed_mps'] == 13
    assert rows[0]['speed_amplitude_mps'] == 4
    assert rows[0]['amplification'] == 2


def test_nonclosing_has_no_finite_ttc():
    c = Config(vehicles=2)
    result = Result(np.array([0., 1.]), np.array([[0., -25.], [10., -15.]]),
                    np.array([[10., 9.], [10., 9.]]), np.zeros((2, 2)), np.zeros((2, 2)), None, ())
    summary, rows = summarize(result, c)
    assert summary['min_ttc_s'] is None
    assert rows[0]['min_ttc_s'] is None
