import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.enforcement.enforcement_agent import (
    generate_enforcement_sites, prioritize_enforcement, generate_action_report,
)


def test_generate_sites():
    sites = generate_enforcement_sites("Delhi", num_sites=20)
    assert len(sites) == 20
    assert "Site_ID" in sites.columns
    assert "Priority_Level" not in sites.columns


def test_prioritize():
    sites = generate_enforcement_sites("Mumbai", num_sites=30)
    prioritized = prioritize_enforcement(sites)
    assert len(prioritized) == 30
    assert "Priority_Score" in prioritized.columns
    assert "Priority_Level" in prioritized.columns
    assert prioritized["Priority_Score"].is_monotonic_decreasing


def test_action_report():
    sites = generate_enforcement_sites("Bengaluru", num_sites=25)
    prioritized = prioritize_enforcement(sites)
    report = generate_action_report(prioritized, "Bengaluru")
    assert report["city"] == "Bengaluru"
    assert report["total_sites"] == 25
    assert len(report["top_actions"]) <= 10
