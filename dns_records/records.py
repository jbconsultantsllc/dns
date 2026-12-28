'''
This module is called from dns_search to query records
'''
import dns.dnssec
import dns.resolver


def _resolve(name, rdtype, missing=None):
    '''
    Look up one record type. Prints the reason and returns None if the lookup fails.
    missing replaces the messages for "no records" and "no such name"
    '''
    try:
        return dns.resolver.resolve(name, rdtype)
    except dns.resolver.NoAnswer:
        print('\n' + (missing or f'No {rdtype} records exist for {name}'))
    except dns.resolver.NXDOMAIN:
        print('\n' + (missing or f'Domain: {name} does not exist'))
    except dns.resolver.NoNameservers:
        # A resolver that checks DNSSEC also fails this way when a domain's DNSSEC is broken
        print(f'\nThe DNS server could not answer for {name}. Its DNSSEC may be broken')
    except dns.resolver.LifetimeTimeout:
        print(f'\nThe lookup timed out for {name}')
    return None


def _print_banner(title):
    '''
    Print a title inside a box of # characters
    '''
    line = '#' * (len(title) + 4)
    print(f'{line}\n# {title} #\n{line}\n')


def _print_records(url_addy, rdtype, title):
    '''
    Look up one record type and print every result under a banner
    '''
    query_result = _resolve(url_addy, rdtype)
    if query_result is None:
        return
    _print_banner(title)
    for record in query_result:
        print(record.to_text())
    print('\n')


def get_a_record(url_addy):
    '''
    Get the IPv4 addresses of the domain
    '''
    _print_records(url_addy, 'A', 'A Records')


def get_aaaa_record(url_addy):
    '''
    Get the IPv6 addresses of the domain
    '''
    _print_records(url_addy, 'AAAA', 'AAAA Records')


def get_ns_server(url_addy):
    '''
    Return the configured name servers for the domain
    '''
    _print_records(url_addy, 'NS', 'Name Servers')


def get_soa_server(url_addy):
    '''
    Return the SOA of the domain
    '''
    _print_records(url_addy, 'SOA', 'Start of Authority')


def get_txt_records(url_addy):
    '''
    Return the TXT records of the domain
    '''
    _print_records(url_addy, 'TXT', 'TXT Records')


def get_mx_records(url_addy):
    '''
    Return the MX records of the domain
    '''
    _print_records(url_addy, 'MX', 'MX Records')


def get_caa_records(url_addy):
    '''
    Get the certificate authorities that can issue for the domain
    '''
    query_result = _resolve(url_addy, 'CAA')
    if query_result is None:
        return
    _print_banner('CAA Records')
    for record in query_result:
        print(f'Full Record: {record.to_text()}')
        print(f'Flags:       {record.flags}')
        print(f'Tag:         {record.tag.decode()}')
        print(f'Value:       {record.value.decode()}')
        print('-' * 30)
    print('\n')


def get_dmarc_records(url_addy):
    '''
    Get the DMARC policy of the domain
    '''
    # A missing _dmarc name only means there's no policy, not that the domain doesn't exist
    query_result = _resolve('_dmarc.' + url_addy, 'TXT',
                            missing=f'No DMARC record exists for {url_addy}')
    if query_result is None:
        return
    _print_banner('DMARC Record')
    for record in query_result:
        # Long TXT records are split into pieces of up to 255 characters
        print(b''.join(record.strings).decode())
    print('\n')


def get_ds_records(url_addy):
    '''
    Check that each published DS record matches one of the domain's keys
    '''
    published = _resolve(url_addy, 'DS')
    if published is None:
        return
    dnskeys = _resolve(url_addy, 'DNSKEY')
    if dnskeys is None:
        return
    _print_banner('DNSSEC Records')
    for ds in published.rrset:
        print(ds.to_text(), '->', ds_status(ds, dnskeys.rrset))
    print('\n')


def ds_status(ds, dnskey_rrset):
    '''
    Compare one DS record with the domain's keys, using the DS record's own digest type
    '''
    try:
        for key in dnskey_rrset:
            # validating=True allows old SHA-1 records, which dnspython refuses otherwise
            if dns.dnssec.make_ds(dnskey_rrset.name, key, ds.digest_type, validating=True) == ds:
                return 'MATCH'
    except dns.dnssec.UnsupportedAlgorithm:
        return 'UNKNOWN DIGEST TYPE'
    return 'NO MATCHING KEY'
