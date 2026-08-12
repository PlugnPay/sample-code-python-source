# sample-code-python-source
Python API (Remote Client / API)

**************************************************************************
** This code is NOT officially supported by Plug 'n Pay Technologies Inc. **
**************************************************************************

This sample posts Remote Client fields to `pnpremote.cgi` with Python 3.14
(`urllib`). You will need to understand the Remote Client Specification
documentation in order to use this module. It is located in the
Documentation/FAQ section of the admin area.

## Requirements

* **Python 3.14+** (latest stable: **3.14.7**, 5 August 2026)
* Standard library only (`urllib.request`, `http.server`, t-strings)
* HTTPS outbound access to `https://pay1.plugnpay.com/payment/pnpremote.cgi`
* A live PlugnPay gateway account
* Your account's **Remote Client Password** (sent as `publisher-password`,
  next to `publisher-name` in the request)

This sample uses Python 3.14 language features (PEP 695 `type` aliases,
PEP 750 t-strings for HTML escaping). It will not parse on older versions.
The removed `cgi` module and deprecated `http.server` CGI mode are not used.

Confirm Python can make outbound HTTPS requests before using this sample.

## Installation

1. Install [Python 3.14](https://www.python.org/downloads/) if needed.
2. Edit `pythonapi/plugnpay.py` and set:
   * `PUBLISHER_NAME` — your PlugnPay gateway account username
   * `PUBLISHER_PASSWORD` — your Remote Client Password
   * `PUBLISHER_EMAIL` — contact email for the transaction
3. Run the sample (CLI or local HTTP server) from this repository.

## Usage

There are two ways to run this script:

1. Local HTTP form (serves `pythonapi/collect.html`):

```bash
python3 pythonapi/plugnpay.py serve
```

Then open http://127.0.0.1:8000/ — optional second argument is the port
(`python3 pythonapi/plugnpay.py serve 8080`).

2. Command-line sample auth (payload is in `sample_fields()`):

```bash
python3 pythonapi/plugnpay.py
```

You can also import `post_transaction` from another Python 3.14 program:

```python
from plugnpay import post_transaction

fields = {
  'publisher-name':     'pnpdemo',
  'publisher-password': 'your_remote_client_password',
  'publisher-email':    'test@plugnpay.com',
  'mode':               'auth',
  'card-name':          'cardtest',
  'card-number':        '4111111111111111',
  'card-exp':           '12/30',
  'card-cvv':           '123',
  'card-amount':        '1.00',
}
transaction = post_transaction(fields)
print(transaction.get('FinalStatus'))
```

Required / common fields:

* `publisher-name` — your PlugnPay gateway account username
* `publisher-password` — your Remote Client Password (same place/manner as
  `publisher-name`)
* `publisher-email` — contact email for the transaction
* `card-name`, `card-number`, `card-exp`, `card-amount`, and other Remote
  Client fields as needed

The script POSTs those fields to `pnpremote.cgi`, parses the response into
a dict, then (in HTTP mode) prints a result page. Check
`transaction['FinalStatus']` (`success`, `badcard`, `fraud`, `problem`).
Set `HANDLE_POST_PROCESS = False` if you want to handle the result yourself.

Put this module behind your own HTTPS terminator in production. The demo
server binds to `127.0.0.1` only.

### Troubleshooting

| Message / symptom | Cause |
| --- | --- |
| `SyntaxError` on `t'''...` or `type Fields` | Python is older than 3.14 |
| `This sample requires Python 3.14 or newer.` | Same — install 3.14+ |
| `Unable to connect to payment gateway` | Network / TLS problem reaching `pay1.plugnpay.com` |
| Blank gateway response | Firewall blocking outbound HTTPS, or SSL/CA problem |
| Blank / missing auth fields | `PUBLISHER_NAME` / `PUBLISHER_PASSWORD` still set to placeholders |
| `Invalid Mode` / unexpected mode errors | Server IP not registered in Security Administration for non-`auth` modes |
| Electronic check failures | Checking account not set up on the PlugnPay account |

Also confirm:

* The gateway account is **Live** and fraud settings are configured
* Non-`auth` modes have the server IP registered in Security Administration
* Electronic checking is enabled on the account before accepting ACH
* Python is 3.14+ and can validate TLS certificates

This sample is small. Most reported problems come from other application
code or a broken SSL setup — debug those first.

## Repository layout

```
sample-code-python-source/
  README.md
  pythonapi/
    plugnpay.py     # Remote Client POST helper (HTTP server, CLI, or import)
    collect.html    # sample HTML form posted to the local server
```

## Support

Provided AS IS. Limited technical support may be available via PlugnPay's
Online Helpdesk after checking this README and the API FAQ.
See [PlugnPay docs](https://docs.plugnpay.com/) and the Remote Client
Specification in Merchant Admin for field details.

Customized versions of this sample are not supported.
