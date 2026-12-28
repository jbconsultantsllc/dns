'''
Tests for the DNSSEC check. No real DNS queries are sent.
'''

import dns.dnssec
import dns.name
import dns.resolver
import dns.rrset
import pytest

from dns_records import records

DOMAIN = 'example.test'
ZONE = dns.name.from_text(DOMAIN)
KEY = '257 3 13 YVXrRhZSTLgPxvwEfWwEAvkNf59ZUq6UXC9yiabPA9Ual6gHy5fh5EkidEdXvd/5m3WHvV/KAhpC4hFQqdlOJw=='


class FakeAnswer:
    def __init__(self, rrset):
        self.rrset = rrset


def make_ds_text(digest):
    key = dns.rrset.from_text(ZONE, 60, 'IN', 'DNSKEY', KEY)[0]
    return dns.dnssec.make_ds(ZONE, key, digest, validating=True).to_text()


def fake_dns(monkeypatch, *ds_records):
    answers = {'DS': ds_records, 'DNSKEY': [KEY]}

    def resolve(name, rdtype, *args, **kwargs):
        return FakeAnswer(dns.rrset.from_text(ZONE, 60, 'IN', rdtype, *answers[rdtype]))
    monkeypatch.setattr(dns.resolver, 'resolve', resolve)


@pytest.mark.parametrize('digest', ['SHA1', 'SHA256', 'SHA384'])
def test_matching_ds(monkeypatch, capsys, digest):
    fake_dns(monkeypatch, make_ds_text(digest))
    records.get_ds_records(DOMAIN)
    assert '-> MATCH' in capsys.readouterr().out


def test_ds_without_a_key(monkeypatch, capsys):
    fake_dns(monkeypatch, '12345 13 2 ' + '00' * 32)
    records.get_ds_records(DOMAIN)
    assert '-> NO MATCHING KEY' in capsys.readouterr().out


def test_unknown_digest_type(monkeypatch, capsys):
    fake_dns(monkeypatch, '12345 13 200 ' + '00' * 32)
    records.get_ds_records(DOMAIN)
    assert '-> UNKNOWN DIGEST TYPE' in capsys.readouterr().out


@pytest.mark.parametrize('error', [
    dns.resolver.NoAnswer(), dns.resolver.NXDOMAIN(), dns.resolver.NoNameservers()])
def test_lookup_errors(monkeypatch, capsys, error):
    def resolve(*args, **kwargs):
        raise error
    monkeypatch.setattr(dns.resolver, 'resolve', resolve)
    records.get_ds_records(DOMAIN)
    assert DOMAIN in capsys.readouterr().out
