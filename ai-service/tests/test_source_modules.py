"""Offline smoke tests for original source-derived AI helpers."""
from app.common.json_cleaner import clean_json
from app.agents.technical.normalizer import normalize_technical
from app.agents.resource_estimation.normalizer import normalize_resource_estimation
from app.schemas import ROIRequest
from app.services.roi_service import calculate_roi

def test_normalizers():
    assert clean_json({"a": None, "b": [None, 0, False], "c": ""}) == {"b": [0, False]}
    assert normalize_technical({}).nb_integrations == 0
    result = normalize_resource_estimation({"ressources": [{"role": "QA", "charge_hj": 5}]})
    assert result.total_hj == 5

def test_roi_direct():
    result = calculate_roi(ROIRequest(mode="DIRECT", investment=1000, annual_gains=2000))
    assert result.annual_gains == 2000
    assert result.roi == 100
    assert result.payback_months == 6
