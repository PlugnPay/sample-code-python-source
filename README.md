# sample-code-python-source
Python API (Remote Client / API)

**************************************************************************
** This code is NOT officially supported by Plug 'n Pay Technologies Inc. **
**************************************************************************

This sample posts Remote Client fields to `pnpremote.cgi` with Python 3
(`urllib`). You will need to understand the Remote Client Specification
documentation in order to use this module. It is located in the
Documentation/FAQ section of the admin area.

## Requirements

* Python 3.8+ (the `cgi` module is not used; it was removed in 3.13)
* Standard library only (`urllib.request` / `urllib.parse`)
* HTTPS outbound access to `https://pay1.plugnpay.com/payment/pnpremote.cgi`
* A live PlugnPay gateway account
* Your account's **Remote Client Password** (sent as `publisher-password`,
  next to `publisher-name` in the request)

Confirm Python can make outbound HTTPS requests before using this sample.

## Installation

1. Place the `pythonapi/` files on a Python-capable host (CGI for the form
   path, or any machine with Python 3 for the CLI path).
2. Edit `pythonapi/plugnpay.py` and set:
   * `PUBLISHER_NAME` — your PlugnPay gateway account username
   * `PUBLISHER_PASSWORD` — your Remote Client Password
   * `PUBLISHER_EMAIL` — contact email for the transaction
3. Optionally host `pythonapi/collect.html` next to the script as a test form.
4. For CGI, mark `plugnpay.py` executable (`chmod 755`) and ensure the
   shebang matches your Python 3 binary.

File permissions (typical): `.py` files `755`, `.html` files `644`.

## Usage

There are two ways to use this script:

1. Post an HTML form to `plugnpay.py` (see `pythonapi/collect.html`).
2. Run it from the command line after setting credentials (sample auth
   payload is in `sample_fields()`).

You can also import `post_transaction` from another Python program:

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
a dict, then (in CGI mode) prints a result page. Check
`transaction['FinalStatus']` (`success`, `badcard`, `fraud`, `problem`).
Set `HANDLE_POST_PROCESS = False` if you want to handle the result yourself.

CLI example (after editing credentials in `plugnpay.py`):

```bash
python3 pythonapi/plugnpay.py
```

### Troubleshooting

| Message / symptom | Cause |
| --- | --- |
| `Unable to connect to payment gateway` | Network / TLS problem reaching `pay1.plugnpay.com` |
| Blank gateway response | Firewall blocking outbound HTTPS, or SSL/CA problem |
| Blank / missing auth fields | `PUBLISHER_NAME` / `PUBLISHER_PASSWORD` still set to placeholders |
| `Invalid Mode` / unexpected mode errors | Server IP not registered in Security Administration for non-`auth` modes |
| Electronic check failures | Checking account not set up on the PlugnPay account |
| CGI prints the result as plain text in the browser | Web server is not executing the script (check shebang, `chmod 755`, CGI config) |

Also confirm:

* The gateway account is **Live** and fraud settings are configured
* Non-`auth` modes have the server IP registered in Security Administration
* Electronic checking is enabled on the account before accepting ACH
* Python is fully patched and can validate TLS certificates

This sample is small. Most reported problems come from other application
code or a broken SSL setup — debug those first.

## Repository layout

```
sample-code-python-source/
  README.md
  pythonapi/
    plugnpay.py     # Remote Client POST helper (CGI, CLI, or import)
    collect.html    # sample HTML form posted to plugnpay.py
```

`plugnpay_api.py` (CGI + `requests`) and `simple_auth.py` (hard-coded CLI
POST) were merged into `pythonapi/plugnpay.py`.

## Support

Provided AS IS. Limited technical support may be available via PlugnPay's
Online Helpdesk after checking this README and the API FAQ.
See [PlugnPay docs](https://docs.plugnpay.com/) and the Remote Client
Specification in Merchant Admin for field details.

Customized versions of this sample are not supported.
