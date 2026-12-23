# dns

A small command-line tool for looking up DNS records. It can also ask 17 public DNS resolvers for the same name, so you can see whether they all agree.

It's useful for checking a DNS change as it spreads, spotting resolvers that give different answers, or pulling a quick set of records for a domain.

## Requirements

- Python 3.11 or newer
- Outbound DNS (port 53), including to public resolvers for `--sentinel`

## Install

```bash
git clone https://github.com/jbconsultantsllc/dns.git
cd dns
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Pick one option. The tool then asks for the name to look up. Enter a domain such as `example.com`, not a full URL with `https://`.

```bash
python dns_search.py --mx
```

```text
Enter in URL: example.com
##############
# MX Records #
##############

10 mail.example.com.
```

| Option | What it does |
| --- | --- |
| `--a` | IPv4 addresses |
| `--aaaa` | IPv6 addresses |
| `--mx` | Mail servers |
| `--ns` | Name servers |
| `--soa` | Start of authority |
| `--txt` | TXT records, including SPF |
| `--sentinel` | Compares answers across public resolvers |
| `--version` | Shows the version |
| `--help` | Lists the options |

To skip the prompt in a script, pipe the name in:

```bash
echo example.com | python dns_search.py --txt
```

## Sentinel mode

`--sentinel` runs a wider check on one domain:

1. Looks up the SOA, NS and TXT records with your system's resolver.
2. Asks each public resolver for the A records, then the AAAA records.
3. Counts the unique addresses found for each type.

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

- Run the tool from the root of the repo. Sentinel mode won't find its resolver list from anywhere else.
- Use a root domain such as `example.com` with `--sentinel`. A name with no SOA, NS or TXT records, such as most `www` hosts, stops it with an error.
- `--mx`, `--ns`, `--soa` and `--txt` also show a Python error when the domain exists but has no record of that type.
- If one resolver times out in sentinel mode, the rest of that address check is skipped.

## Project layout

```text
dns_search.py              Command-line entry point
dns_records/records.py     Single-record lookups
resolver/sentinel.py       Multi-resolver comparison
resolver/dns_servers.csv   Public resolvers used by sentinel mode
```

## Contributing

Issues and pull requests are welcome.

## License

[Apache License 2.0](LICENSE). Written by [Jason Brown](https://jasonbrown.us) for [jb Consultants LLC](https://github.com/jbconsultantsllc).
