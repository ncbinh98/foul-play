"""nexus: how much TeamDatasets is trusted when only a few team sets match (FoulPlayConfig.team_datasets_min_sets)."""
from fp.config import FoulPlayConfig
from fp.search.standard_battles import _team_dataset_trust


def test_default_keeps_upstream_behaviour(monkeypatch):
    monkeypatch.setattr(FoulPlayConfig, "team_datasets_min_sets", 0, raising=False)
    assert _team_dataset_trust(1) == 1.0


def test_trust_scales_with_matching_sets(monkeypatch):
    monkeypatch.setattr(FoulPlayConfig, "team_datasets_min_sets", 10, raising=False)
    assert _team_dataset_trust(1) == 0.1
    assert _team_dataset_trust(5) == 0.5
    assert _team_dataset_trust(30) == 1.0
