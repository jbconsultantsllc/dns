'''
Tests for the DNS lookups. No real DNS queries are sent.
'''

import dns.resolver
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


@pytest.mark.parametrize('lookup', LOOKUPS)
@pytest.mark.parametrize('error', [dns.resolver.NoAnswer(), dns.resolver.NXDOMAIN()])
def test_handles_missing_records(monkeypatch, capsys, lookup, error):
    fake_resolve(monkeypatch, error)
    lookup(DOMAIN)
    assert DOMAIN in capsys.readouterr().out
