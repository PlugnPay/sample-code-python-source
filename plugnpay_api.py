#!/usr/bin/env python -W ignore::DeprecationWarning

import cgi
import requests
import os

import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning) 

# ****************************************************************************
# ** This code is NOT officially supported by Plug 'n Pay Technologies Inc. **
# ****************************************************************************

# You will need to understand the 'Remote Client Specification' documentation
# in order to use this module.  It is located in the 'Documentation/FAQ' section
# of the admin area.

# Refer to README file for complete instructions

form = cgi.FieldStorage()

# hard code these fields
publisher_name = '';
publisher_password = '';
ipaddress = os.getenv('REMOTE_ADDR')

pnp_request = {
  'publisher-name' : publisher_name,
  'publisher-password' : publisher_password,
  'ipaddress' : ipaddress,
}

# these are the fields we're trying to collect from the POST input
pnp_fields = ['card-name', 'card-number', 'card-exp', 'card-cvv', 'card-amount', 'email', 'phone', 'fax', 'card-name', 'card-address1', 'card-address2', 'card-zip', 'card-city', 'card-state', 'card-country', 'shipname', 'address1', 'address2', 'zip', 'state', 'country', 'acct_code']   

for x in pnp_fields:
  if form.getvalue(x):
    pnp_request[x] = form.getvalue(x) 

# setup the request headers
headers = {
  'User-Agent': 'python',
  'Content-Type': 'application/x-www-form-urlencoded',
}

# perform the HTTPS Post to PlugnPay
r = requests.post(url = 'https://pay1.plugnpay.com/payment/pnpremote.cgi', data = pnp_request) 

# parse the response
resp = cgi.parse_qs(r.text)

# display the response
print("Response Data:\n")
for keys,values in resp.items():
  print(keys)
  print(values)

print("\n-------------------------------------------\n");

# redirect to URL
redirectURL = ''
if resp['FinalStatus'] == 'success':
  redirectURL = "success.htm"
elif resp['FinalStatus'] == 'badcard':
  redirectURL = "badcard.htm"
elif resp['FinalStatus'] == 'fraud':
  redirectURL = "fraud.htm"
else:
  redirectURL = "problem.htm"

print("Content-Type: text/html\n\n")
print("<html>")
print("<head>")
print('<meta http-equiv="refresh" content="0;url='+str(redirectURL)+'" />')
print("</head>")
print("</html>")

