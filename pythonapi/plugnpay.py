#!/usr/bin/env python3
"""PlugnPay Remote Client sample (Python).

This code is NOT officially supported by Plug 'n Pay Technologies Inc.

You will need the Remote Client Specification (Documentation/FAQ in Merchant
Admin) to use this module. See the README for complete instructions.

Set PUBLISHER_NAME / PUBLISHER_PASSWORD / PUBLISHER_EMAIL below, then either:

  * Post an HTML form to this script (see collect.html)
  * Run it from the command line for a sample auth
  * Import post_transaction() from another Python program
"""

import os
import sys
from html import escape
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode
from urllib.request import Request, urlopen

PNP_POST_URL = 'https://pay1.plugnpay.com/payment/pnpremote.cgi'

# Set PnP account credentials here (not in the HTML form):
PUBLISHER_NAME = '{gateway_account}'      # replace with your PlugnPay account username
PUBLISHER_PASSWORD = '{api_password}'     # replace with your Remote Client Password
PUBLISHER_EMAIL = '{publisher_email}'     # replace with your contact email

# Set to False if you will handle FinalStatus yourself after post_transaction().
HANDLE_POST_PROCESS = True

# Optional Remote Client fields copied from the form when present.
FORM_FIELDS = (
    'card-name',
    'card-number',
    'card-exp',
    'card-cvv',
    'card-amount',
    'email',
    'phone',
    'fax',
    'card-address1',
    'card-address2',
    'card-zip',
    'card-city',
    'card-state',
    'card-country',
    'acct_code',
)

SHIP_FIELDS = (
    'shipname',
    'address1',
    'address2',
    'city',
    'state',
    'zip',
    'country',
)

RESULT_MESSAGES = {
    'success': 'Thank you for your purchase.',
    'badcard': 'Your transaction failed.',
    'fraud': 'Transaction info entered was fraudulent.',
    'problem': 'There was a problem running your transaction.',
}


def parse_gateway_response(body):
    parsed = parse_qs(body, keep_blank_values=True)
    return {key: values[-1] if values else '' for key, values in parsed.items()}


def post_transaction(fields, timeout=30):
    """POST Remote Client fields to pnpremote.cgi and return a flat dict."""
    body = urlencode(fields).encode('utf-8')
    request = Request(PNP_POST_URL, data=body, method='POST')
    request.add_header('Content-Type', 'application/x-www-form-urlencoded')
    request.add_header('User-Agent', 'python')
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read().decode('utf-8', errors='replace')
    except URLError as exc:
        return {
            'FinalStatus': 'problem',
            'MErrMsg': 'Unable to connect to payment gateway: %s' % exc.reason,
        }
    if not raw:
        return {
            'FinalStatus': 'problem',
            'MErrMsg': 'Blank gateway response. Check outbound HTTPS / firewall / CA certs.',
        }
    return parse_gateway_response(raw)


def read_form():
    method = os.environ.get('REQUEST_METHOD', '').upper()
    if method == 'POST':
        length = int(os.environ.get('CONTENT_LENGTH') or 0)
        raw = sys.stdin.read(length)
    elif method == 'GET':
        raw = os.environ.get('QUERY_STRING', '')
    else:
        return {}
    parsed = parse_qs(raw, keep_blank_values=True)
    return {key: values[-1] if values else '' for key, values in parsed.items()}


def build_request(form):
    """Build the gateway payload. Credentials always come from this file."""
    fields = {
        'publisher-name': PUBLISHER_NAME,
        'publisher-password': PUBLISHER_PASSWORD,
        'publisher-email': PUBLISHER_EMAIL,
        'mode': form.get('mode') or 'auth',
        'ipaddress': os.environ.get('REMOTE_ADDR', ''),
    }
    for name in FORM_FIELDS:
        value = form.get(name)
        if value:
            fields[name] = value
    if form.get('shipname'):
        fields['shipinfo'] = '1'
        fields['shipname'] = form.get('shipname')
        fields['address1'] = form.get('address1') or fields.get('card-address1', '')
        fields['address2'] = form.get('address2') or fields.get('card-address2', '')
        fields['city'] = form.get('city') or fields.get('card-city', '')
        fields['state'] = form.get('state') or fields.get('card-state', '')
        fields['zip'] = form.get('zip') or fields.get('card-zip', '')
        fields['country'] = form.get('country') or fields.get('card-country', '')
    else:
        for name in SHIP_FIELDS:
            value = form.get(name)
            if value:
                fields[name] = value
    return fields


def sample_fields():
    """CLI demo payload. Replace card data / credentials before a live test."""
    return {
        'publisher-name': PUBLISHER_NAME,
        'publisher-password': PUBLISHER_PASSWORD,
        'publisher-email': PUBLISHER_EMAIL,
        'mode': 'auth',
        'card-amount': '1.00',
        'card-name': 'cardtest',
        'card-address1': '123 Main St',
        'card-address2': 'Apt 2B',
        'card-city': 'Townsville',
        'card-state': 'NY',
        'card-zip': '12345',
        'card-country': 'US',
        'card-number': '4111111111111111',
        'card-exp': '12/30',
        'card-cvv': '123',
    }


def render_result(transaction):
    status = transaction.get('FinalStatus') or 'error'
    order_id = transaction.get('orderID', '')
    err_msg = transaction.get('MErrMsg', '')
    message = RESULT_MESSAGES.get(
        status, 'There was an error processing your transaction.'
    )
    title = escape(status[:1].upper() + status[1:] if status else 'Error')
    parts = [
        'Content-Type: text/html; charset=utf-8',
        '',
        '<!DOCTYPE html>',
        '<html lang="en-US">',
        '<head>',
        '<meta charset="utf-8">',
        '<title>%s</title>' % title,
        '</head>',
        '<body>',
        '<p>%s</p>' % escape(message),
    ]
    if order_id:
        parts.append('<p>Order ID: %s</p>' % escape(order_id))
    if status != 'success' and err_msg:
        parts.append('<p>%s</p>' % escape(err_msg))
    parts.extend(['</body>', '</html>'])
    sys.stdout.write('\n'.join(parts) + '\n')


def print_pairs(transaction):
    for key in sorted(transaction):
        sys.stdout.write('%s=%s\n' % (key, transaction[key]))


def main():
    if os.environ.get('REQUEST_METHOD'):
        transaction = post_transaction(build_request(read_form()))
        if HANDLE_POST_PROCESS:
            render_result(transaction)
        else:
            sys.stdout.write('Content-Type: text/plain; charset=utf-8\n\n')
            print_pairs(transaction)
        return

    transaction = post_transaction(sample_fields())
    print_pairs(transaction)


if __name__ == '__main__':
    main()
