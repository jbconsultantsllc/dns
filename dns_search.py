#!/usr/bin/python3

'''
Script to perform various DNS query tasks
'''

__author__ = 'Jason Brown'
__email__ = 'jason@jasonbrown.us'
__date__ = '20261228'

from control.args import parse_args
from dns_records import records
from resolver import sentinel

def main(args, url_addy):
    if True not in vars(args).values():
        args.a = True
    if args.a:
        records.get_a_record(url_addy)
    if args.aaaa:
        records.get_aaaa_record(url_addy)
    if args.caa:
        records.get_caa_records(url_addy)
    if args.ns:
        records.get_ns_server(url_addy)
    if args.mx:
        records.get_mx_records(url_addy)
    if args.dmarc:
        records.get_dmarc_records(url_addy)
    if args.soa:
        records.get_soa_server(url_addy)
    if args.txt:
        records.get_txt_records(url_addy)
    if args.ds:
        records.get_ds_records(url_addy)
    if args.sentinel:
        sentinel.get_a_addresses(url_addy)
        sentinel.get_aaaa_addresses(url_addy)

if __name__ == '__main__':
    args = parse_args()
    url_addy = args.url or input('Enter in URL: ').strip()
    main(args, url_addy)




