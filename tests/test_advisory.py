import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from src.advisory.health_advisory import get_health_advisory, get_vulnerable_advisory


def test_health_advisory_en():
    adv = get_health_advisory(150, "Delhi", language="en")
    assert adv["category"] in ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe"]
    assert len(adv["advisory_en"]) > 10


def test_health_advisory_hi():
    adv = get_health_advisory(350, "Mumbai", language="Hindi")
    assert len(adv["advisory_local"]) > 10


def test_health_advisory_severe():
    adv = get_health_advisory(450, "Kolkata", language="en")
    assert adv["category"] == "Severe"


def test_health_advisory_good():
    adv = get_health_advisory(30, "Bengaluru", language="en")
    assert adv["category"] == "Good"


def test_vulnerable_advisory_high():
    vuln = get_vulnerable_advisory(250)
    assert vuln["risk_level"] in ["high", "very_high", "critical"]
    assert len(vuln["advisories"]) > 0


def test_vulnerable_advisory_low():
    vuln = get_vulnerable_advisory(40)
    assert vuln["risk_level"] == "none"
    assert len(vuln["advisories"]) == 0
