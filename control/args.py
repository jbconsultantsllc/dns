import argparse
from control import __version__

def parse_args():
    parser = argparse.ArgumentParser(description='DNS Lookups')
    parser.add_argument('url', nargs='?', help='Domain to look up (read from stdin if omitted)')
    
    dns_lookup_grp = parser.add_argument_group('Individual Lookups')
    dns_lookup_grp.add_argument('-a', action='store_true', help='Lookup A Records')
    dns_lookup_grp.add_argument('-aaaa', action='store_true', help='Lookup AAAA Records')
    dns_lookup_grp.add_argument('-caa', action='store_true', help='Lookup CAA Records')
    dns_lookup_grp.add_argument('-dmarc', action='store_true', help='Lookup DMARC Records')
    dns_lookup_grp.add_argument('-ds', action='store_true', help='Lookup DNSSEC Records')
    dns_lookup_grp.add_argument('-ns', action='store_true', help='Lookup NS Records')
    dns_lookup_grp.add_argument('-mx', action='store_true', help='Lookup MX Records')
    dns_lookup_grp.add_argument('-soa', action='store_true', help='Lookup SOA Records')
    dns_lookup_grp.add_argument('-txt', action='store_true', help='Lookup TXT Records')


    dns_lookup_grp.add_argument('-s', '--sentinel', action='store_true', help='Perform Multiple DNS Lookups')
    dns_lookup_grp.add_argument('-v', '--version', action='version', version=f'%(prog)s {__version__}', help='Show version and exit')

    args = parser.parse_args()

    return args