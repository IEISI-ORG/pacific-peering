"""The report appendix lists excluded ASNs, except those the owner wants left out of it."""

from pacific_peering.analysis.data_quality_issues import DATA_QUALITY_ISSUES, issues_from_excluded
from pacific_peering.discovery.excluded_asns import EXCLUDED_ASNS, ExcludedAsn


def _entry(asn: int, **kwargs) -> ExcludedAsn:
    return ExcludedAsn(asn=asn, country_cc="VU", name="Example", category="offshore_hosted", note="n", **kwargs)


def test_an_excluded_asn_is_listed_unless_marked_otherwise():
    issues = issues_from_excluded((_entry(64500), _entry(64501, in_report=False)))
    assert [i.title for i in issues] == ["AS64500 (Example) -- registered VU"]


def test_as136996_stays_excluded_but_is_not_in_the_report():
    """Owner, 2026-12-03. Dropping the entry instead would put it back in scope: APNIC delegates it to VU."""
    assert 136996 in {e.asn for e in EXCLUDED_ASNS}
    text = " ".join(f"{i.title} {i.description}" for i in DATA_QUALITY_ISSUES)
    assert "136996" not in text
    assert "Pacific Networks" not in text
