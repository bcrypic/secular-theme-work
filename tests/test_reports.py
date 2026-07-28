from scripts.generate_html_reports import CASES, report_html


def test_dotcom_report_has_mechanism_audit_and_dated_mixed_validation():
    report = report_html(next(case for case in CASES if case["slug"] == "dotcom_infrastructure"))

    assert "Mechanism Audit: Fiber Buildout" in report
    assert "Ciena confirms DWDM reaches live networks" in report
    assert "Deployment broadens and the first price warning appears" in report
    assert "SDL supplier earnings validate optical demand" in report
    assert "Ciena shows demand breadth and deeper price erosion" in report
    assert "Retrospective operating confirmation" in report
    assert 'href="#S18"' in report


def test_every_case_has_rich_spine_mechanism_audit_and_decision_framework():
    for case in CASES:
        report = report_html(case)

        assert case.get("spine")
        assert case.get("mechanism_audit")
        assert case.get("decision_framework")
        assert "Causal Spine" in report
        assert "Mechanism Audit:" in report
        assert case["decision_framework"]["title"] in report
