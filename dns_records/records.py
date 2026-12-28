'''
This module is called from dns_search to query records
'''
import dns.dnssec
import dns.resolver

def get_a_record(url_addy):
    '''
    Get the IP address of the associated A record
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'A')
        print('#############')
        print('# A Records #')
        print('#############\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo A records exist for ', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')

def get_aaaa_record(url_addy):
    '''
    Get the IP address of the associated A record
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'AAAA')
        print('################')
        print('# AAAA Records #')
        print('################\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo AAAA records exist for ', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')

def get_caa_records(url_addy):
    try:
        answers = dns.resolver.resolve(url_addy, 'CAA')
        for rdata in answers:
            # rdata is an instance of dns.rdtypes.ANY.CAA.CAA
            print(f"Full Record: {rdata.to_text()}")
            print(f"Flags:       {rdata.flags}")
            print(f"Tag:         {rdata.tag.decode('utf-8')}")
            print(f"Value:       {rdata.value.decode('utf-8')}")
            print("-" * 30)

    except dns.resolver.NoAnswer:
        print(f"No CAA records found for {url_addy}")
    except dns.resolver.NXDOMAIN:
        print(f"Domain {url_addy} does not exist")

def get_ns_server(url_addy):
    '''
    Return the configured name servers for the domain
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'NS')
        print('################')
        print('# Name Servers #')
        print('################\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo NS records exist for', url_addy)
    except dns.resolver.NXDOMAIN:
        print('\nDomain ', url_addy, 'does not exist')

def get_soa_server(url_addy):
    '''
    Return the SOA of the domain
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'SOA')
        print('######################')
        print('# Start of Authority #')
        print('######################\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo SOA records exist for', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')

def get_txt_records(url_addy):
    '''
    Return the TXT records of the domain
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'TXT')
        print('###############')
        print('# TXT Records #')
        print('###############\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo TXT records exist for', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')

def get_mx_records(url_addy):
    '''
    Return the MX records of the domain
    '''
    try:
        query_result = dns.resolver.resolve(url_addy, 'MX')
        print('##############')
        print('# MX Records #')
        print('##############\n')
        for fqdn in query_result:
            print(fqdn.to_text())
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo MX records exist for', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')

def get_dmarc_records(url_addy):
    '''
    Get the DMARC policy of the domain
    '''
    try:
        query_result = dns.resolver.resolve('_dmarc.' + url_addy, 'TXT')
        print('################')
        print('# DMARC Record #')
        print('################\n')
        for record in query_result:
            print(b''.join(record.strings).decode())
        print('\n')
    except (dns.resolver.NoAnswer, dns.resolver.NXDOMAIN):
        print('\nNo DMARC record exists for', url_addy)

def get_ds_records(url_addy):
    '''
    Check that each published DS record matches one of the domain's keys
    '''
    try:
        published = dns.resolver.resolve(url_addy, 'DS').rrset
        dnskey_rrset = dns.resolver.resolve(url_addy, 'DNSKEY').rrset

        print('##################')
        print('# DNSSEC Records #')
        print('##################\n')

        for ds in published:
            print(ds.to_text(), '->', ds_status(ds, dnskey_rrset))
        print('\n')
    except dns.resolver.NoAnswer:
        print('\nNo DS or DNSKEY records exist for', url_addy)
    except dns.resolver.NXDOMAIN:
        print('Domain:', url_addy, 'does not exist')
    except dns.resolver.NoNameservers:
        print('Lookup refused for', url_addy, '- DNSSEC may be broken')


def ds_status(ds, dnskey_rrset):
    '''
    Compare one DS record with the domain's keys, using the DS record's own digest type
    '''
    try:
        for key in dnskey_rrset:
            if dns.dnssec.make_ds(dnskey_rrset.name, key, ds.digest_type, validating=True) == ds:
                return 'MATCH'
    except dns.dnssec.UnsupportedAlgorithm:
        return 'UNKNOWN DIGEST TYPE'
    return 'NO MATCHING KEY'