#!/usr/bin/env python3
"""PlugnPay Remote Client sample (Python 3.14+).

This code is NOT officially supported by Plug 'n Pay Technologies Inc.

You will need the Remote Client Specification (Documentation/FAQ in Merchant
Admin) to use this module. See the README for complete instructions.

Set PUBLISHER_NAME / PUBLISHER_PASSWORD / PUBLISHER_EMAIL below, then either:

  * python3 plugnpay.py serve   — local HTTP form (collect.html)
  * python3 plugnpay.py         — command-line sample auth
  * from plugnpay import post_transaction
"""

import sys

if sys.version_info < (3, 14):
    raise SystemExit('This sample requires Python 3.14 or newer.')

from html import escape
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from string.templatelib import Interpolation, Template
from urllib.error import URLError
from urllib.parse import parse_qs, urlencode
from urllib.request import Request, urlopen

type Fields = dict[str, str]

PNP_POST_URL = 'https://pay1.plugnpay.com/payment/pnpremote.cgi'
COLLECT_HTML = Path(__file__).with_name('collect.html')
DEFAULT_PORT = 8000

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


def flatten_query(body: str) -> Fields:
    parsed = parse_qs(body, keep_blank_values=True)
    return {key: values[-1] if values else '' for key, values in parsed.items()}


def html(template: Template) -> str:
    """Render a PEP 750 t-string with HTML-escaped interpolations."""
    parts: list[str] = []
    for item in template:
        match item:
            case str() as text:
                parts.append(text)
            case Interpolation(value=value):
                parts.append(escape(str(value), quote=True))
    return ''.join(parts)


def post_transaction(fields: Fields, timeout: float = 30) -> Fields:
    """POST Remote Client fields to pnpremote.cgi and return a flat dict."""
    body = urlencode(fields).encode('utf-8')
    request = Request(PNP_POST_URL, data=body, method='POST')
    request.add_header('Content-Type', 'application/x-www-form-urlencoded')
    request.add_header(
        'User-Agent',
        f'python/{sys.version_info.major}.{sys.version_info.minor}',
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read().decode('utf-8', errors='replace')
    except URLError as exc:
        return {
            'FinalStatus': 'problem',
            'MErrMsg': f'Unable to connect to payment gateway: {exc.reason}',
        }
    if not raw:
        return {
            'FinalStatus': 'problem',
            'MErrMsg': 'Blank gateway response. Check outbound HTTPS / firewall / CA certs.',
        }
    return flatten_query(raw)


def build_request(form: Fields, *, client_ip: str = '') -> Fields:
    """Build the gateway payload. Credentials always come from this file."""
    fields: Fields = {
        'publisher-name': PUBLISHER_NAME,
        'publisher-password': PUBLISHER_PASSWORD,
        'publisher-email': PUBLISHER_EMAIL,
        'mode': form.get('mode') or 'auth',
        'ipaddress': client_ip,
    }
    for name in FORM_FIELDS:
        value = form.get(name)
        if value:
            fields[name] = value
    if form.get('shipname'):
        fields['shipinfo'] = '1'
        fields['shipname'] = form.get('shipname', '')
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


def sample_fields() -> Fields:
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


def render_result(transaction: Fields) -> str:
    status = transaction.get('FinalStatus') or 'error'
    order_id = transaction.get('orderID', '')
    err_msg = transaction.get('MErrMsg', '')
    message = RESULT_MESSAGES.get(
        status, 'There was an error processing your transaction.'
    )
    title = status[:1].upper() + status[1:] if status else 'Error'
    page = html(t'''<!DOCTYPE html>
<html lang="en-US">
<head>
<meta charset="utf-8">
<title>{title}</title>
</head>
<body>
<p>{message}</p>
''')
    if order_id:
        page += html(t'<p>Order ID: {order_id}</p>\n')
    if status != 'success' and err_msg:
        page += html(t'<p>{err_msg}</p>\n')
    return page + '</body>\n</html>\n'


def print_pairs(transaction: Fields) -> None:
    for key in sorted(transaction):
        print(f'{key}={transaction[key]}')


def pairs_text(transaction: Fields) -> str:
    return ''.join(f'{key}={transaction[key]}\n' for key in sorted(transaction))


class RemoteClientHandler(BaseHTTPRequestHandler):
    """Stdlib replacement for CGI (http.server CGI support is deprecated)."""

    def do_GET(self) -> None:
        path = self.path.split('?', 1)[0]
        if path in {'/', '/collect.html'}:
            if not COLLECT_HTML.is_file():
                self._send(404, 'text/plain; charset=utf-8', b'collect.html not found\n')
                return
            self._send(200, 'text/html; charset=utf-8', COLLECT_HTML.read_bytes())
            return
        self._send(404, 'text/plain; charset=utf-8', b'Not found\n')

    def do_POST(self) -> None:
        length = int(self.headers.get('Content-Length', '0') or 0)
        raw = self.rfile.read(length).decode('utf-8', errors='replace')
        form = flatten_query(raw)
        transaction = post_transaction(
            build_request(form, client_ip=self.client_address[0])
        )
        if HANDLE_POST_PROCESS:
            body = render_result(transaction).encode('utf-8')
            self._send(200, 'text/html; charset=utf-8', body)
        else:
            self._send(200, 'text/plain; charset=utf-8', pairs_text(transaction).encode('utf-8'))

    def _send(self, code: int, content_type: str, body: bytes) -> None:
        self.send_response(code)
        self.send_header('Content-Type', content_type)
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def run_server(port: int = DEFAULT_PORT) -> None:
    server = HTTPServer(('127.0.0.1', port), RemoteClientHandler)
    print(f'Serving collect.html on http://127.0.0.1:{port}/  (Ctrl+C to stop)', flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print('\nStopped.')
    finally:
        server.server_close()


def main() -> None:
    if sys.argv[1:] and sys.argv[1] == 'serve':
        port = DEFAULT_PORT
        if len(sys.argv) >= 3:
            port = int(sys.argv[2])
        run_server(port)
        return

    transaction = post_transaction(sample_fields())
    print_pairs(transaction)


if __name__ == '__main__':
    main()
