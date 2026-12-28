![DNS CLI architecture](images/dns_logo.jpeg)
[![Tests](https://github.com/jbconsultantsllc/dns/actions/workflows/tests.yml/badge.svg?branch=main)](https://github.com/jbconsultantsllc/dns/actions/workflows/tests.yml)
[![CodeQL](https://github.com/jbconsultantsllc/dns/actions/workflows/github-code-scanning/codeql/badge.svg?branch=main)](https://github.com/jbconsultantsllc/dns/actions/workflows/github-code-scanning/codeql)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/github/license/jbconsultantsllc/dns)](LICENSE)

# dns

A small command-line tool for looking up DNS records. It can also ask 16 public DNS resolvers for the same name, so you can see whether they all agree.

It's useful for checking a DNS change as it spreads, spotting resolvers that give different answers, or pulling a quick set of records for a domain.

## Requirements

- Python 3.11 or newer
- Outbound DNS (port 53), including to public resolvers for sentinel mode

## Install

```bash
git clone https://github.com/jbconsultantsllc/dns.git
cd dns
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Pick one or more record types and give the name to look up. Enter a domain such as `example.com`, not a full URL with `https://`.

```bash
python dns_search.py -mx example.com
```

```text
##############
# MX Records #
##############

10 mail.example.com.
```

| Option | What it does |
| --- | --- |
| `-a` | IPv4 addresses |
| `-aaaa` | IPv6 addresses |
| `-mx` | Mail servers |
| `-ns` | Name servers |
| `-soa` | Start of authority |
| `-txt` | TXT records, including SPF |
| `-ds` | Whether the domain's DNSSEC key matches the DS record at its registry |
| `-s`, `--sentinel` | IPv4 and IPv6 addresses from every public resolver on the list |
| `-v`, `--version` | Shows the version |
| `-h`, `--help` | Lists the options |

Combine options to look up several record types at once:

```bash
python dns_search.py -a -aaaa -mx example.com
```

If you leave out the name, the tool asks for it. You can also pipe it in:

```bash
echo example.com | python dns_search.py -txt
```

## DNSSEC check

DNSSEC only protects a domain when the DS record published by its parent zone (such as `.com`) matches the domain's own key-signing key. `-ds` compares the two:

```bash
python dns_search.py -ds example.com
```

```text
##################
# DNSSEC Records #
##################

12345 13 2 <digest> -> MATCH
```

Each line is the DS record that one of the domain's key-signing keys should have, followed by the result:

| Result | Meaning |
| --- | --- |
| `MATCH` | The parent zone publishes a DS record for this key |
| `NOT PUBLISHED` | The parent zone publishes DS records, but none for this key. That's normal for a spare key during a key change. If no key matches, DNSSEC is broken |
| `No answer` | The domain has no DS record or no keys, so DNSSEC isn't fully set up |

This checks that the records match. It doesn't verify signatures, so use a tool such as [DNSViz](https://dnsviz.net/) for a full check.

## Sentinel mode

Sentinel mode checks one name against every public resolver on the list:

```bash
python dns_search.py -s example.com
```

It then:

1. Asks each public resolver for the A records and counts the unique addresses.
2. Does the same for the AAAA records.

```text
#- Google ( 8.8.8.8 ) -#
---------------
192.0.2.10
---------------
#- Quad9 ( 9.9.9.9 ) -#
---------------
192.0.2.10
---------------
...
Total number of unique addresses:  1
```

More than one unique address isn't always a problem. Large sites and CDNs often return different addresses by location.

### Change the resolvers

Edit `resolver/dns_servers.csv`. Each line is a name and an IP address, with no header or blank lines:

```csv
Google,8.8.8.8
Quad9,9.9.9.9
```

> [!NOTE]
> Sentinel mode sends the name you enter to every resolver on the list, and they're run by third parties in several countries. Trim the list before you look up internal or sensitive names.

## Known limitations

- If you give a name but no record type, the tool exits without printing anything.
- Run the tool from the root of the repo. Sentinel mode won't find its resolver list from anywhere else.
- Sentinel mode shows a Python error if the domain doesn't exist or a resolver refuses the query.
- `-ds` shows a Python error if the domain doesn't exist or the resolver refuses the query. A resolver that validates DNSSEC refuses when a domain's DNSSEC is broken.
- `-ds` only compares SHA-256 DS records. A domain that publishes only another type, such as SHA-384, shows `NOT PUBLISHED`.
- If one resolver times out or returns no addresses in sentinel mode, the rest of that address check is skipped.

## Project layout

```text
dns_search.py              Command-line entry point
control/args.py            Command-line options
dns_records/records.py     Single-record lookups and the DNSSEC check
resolver/sentinel.py       Multi-resolver comparison
resolver/dns_servers.csv   Public resolvers used by sentinel mode
```

## Contributing

Issues and pull requests are welcome.

## License

[Apache License 2.0](LICENSE). Written by [Jason Brown](https://jasonbrown.us) for [jb Consultants LLC](https://github.com/jbconsultantsllc).
