import pytest
from config import excel_idm_sensitivity_config
from models.idm import acceleration


def test_excel_idm_first_sample():
    # Sheet1 H3/I3: workbook position difference is 30 m, v=20, predecessor=22.
    # At this sample the specification's max(0, ...) does not alter the formula.
    c = excel_idm_sensitivity_config()
    assert acceleration(30, 20, 22, c) == pytest.approx(0.51346362546756785)
    assert c.vehicles == 5
    assert c.initial_gap == 32
