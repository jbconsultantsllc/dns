'''
Tests for the DNS lookups. No real DNS queries are sent.
'''

import dns.resolver
import dns.rrset
import pytest

from dns_records import records

DOMAIN = 'example.test'

LOOKUPS = [
    records.get_a_record,
    records.get_aaaa_record,
    records.get_ns_server,
    records.get_mx_records,
    records.get_soa_server,
    records.get_txt_records,
]


class FakeRecord:
    def __init__(self, text):
        self.text = text

    def to_text(self):
        return self.text


def fake_resolve(monkeypatch, result):
    '''Make dns.resolver.resolve return a list, or raise an exception'''
    def resolve(*args, **kwargs):
        if isinstance(result, Exception):
            raise result
        return result
    monkeypatch.setattr(dns.resolver, 'resolve', resolve)


@pytest.mark.parametrize('lookup', LOOKUPS)
def test_prints_the_record(monkeypatch, capsys, lookup):
    fake_resolve(monkeypatch, [FakeRecord('test-value')])
    lookup(DOMAIN)
    assert 'test-value' in capsys.readouterr().out


def test_caa(monkeypatch, capsys):
    fake_resolve(monkeypatch, dns.rrset.from_text(DOMAIN + '.', 60, 'IN', 'CAA', '0 issue "ca.test"'))
    records.get_caa_records(DOMAIN)
    assert 'ca.test' in capsys.readouterr().out


def test_dmarc_joins_split_records(monkeypatch, capsys):
    fake_resolve(monkeypatch, dns.rrset.from_text(
        '_dmarc.' + DOMAIN + '.', 60, 'IN', 'TXT', '"v=DMARC1; " "p=reject"'))
    records.get_dmarc_records(DOMAIN)
    assert 'v=DMARC1; p=reject' in capsys.readouterr().out


@pytest.mark.parametrize('lookup', LOOKUPS + [
    records.get_caa_records, records.get_dmarc_records, records.get_ds_records])
@pytest.mark.parametrize('error', [
    dns.resolver.NoAnswer(),
    dns.resolver.NXDOMAIN(),
    dns.resolver.NoNameservers(),
    dns.resolver.LifetimeTimeout(timeout=5, errors=[]),
])
def test_handles_failed_lookups(monkeypatch, capsys, lookup, error):
    fake_resolve(monkeypatch, error)
    lookup(DOMAIN)
    assert DOMAIN in capsys.readouterr().out
