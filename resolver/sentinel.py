'''
Sentinel is used to query a singular record across
several public DNS servers
'''

import csv
import dns.resolver

def get_a_addresses(url_addy):

    '''
    Get a list of A records and display them in SDOUT
    '''

    unique_addresses = []
    nserver = {}
    with open('resolver/dns_servers.csv', 'r', encoding='utf-8') as fqdn:
        for dns_resolver, ip_address in csv.reader(fqdn):
            nserver[dns_resolver] = ip_address

    try:
        print(f'##################')
        print(f'# IPv4 Addresses #')
        print(f'##################\n')
        for x, y in nserver.items():
            resolver = dns.resolver.Resolver(configure=False)
            resolver.nameservers = [y]
            print(f'#-', x, '(', y, ')', '-#')
            query_result = resolver.resolve(url_addy, 'A')
            print('---------------')
            for fqdn in query_result:
                print(fqdn.to_text())
                unique_addresses.append(fqdn.to_text())
            print('---------------')
        cnt = len(set(unique_addresses))
        print('Total number of unique addresses: ', cnt, '\n')
    except dns.resolver.NoAnswer:
        print('***ERROR*** >>> No A records exist for ', url_addy)
    except dns.resolver.LifetimeTimeout:
        print('\n')
        print('***ERROR*** >>> Age timeout\n')

def get_aaaa_addresses(url_addy):

    '''
    Get a list of AAAA records and display them in SDOUT
    '''

    nserver = {}
    unique_addresses = []
    with open('resolver/dns_servers.csv', 'r', encoding='utf-8') as fqdn:
        for dns_resolver, ip_address in csv.reader(fqdn):
            nserver[dns_resolver] = ip_address

    try:
        print(f'##################')
        print(f'# IPv6 Addresses #')
        print(f'##################\n')
        for x, y in nserver.items():
            resolver = dns.resolver.Resolver(configure=False)
            resolver.nameservers = [y]
            print(f'#-', x, '(', y, ')', '-#')
            query_result = resolver.resolve(url_addy, 'AAAA')
            print('---------------')
            for fqdn in query_result:
                print(fqdn.to_text())
                unique_addresses.append(fqdn.to_text())
            print('---------------')
        cnt = len(set(unique_addresses))
        print('Total number of unique addresses: ',cnt, '\n')
    except dns.resolver.NoAnswer:
        print('\n')
        print('***ERROR*** >>> No AAAA records exist for', url_addy)
    except dns.resolver.LifetimeTimeout:
        print('\n')
        print('***ERROR*** >>> Age timeout')
