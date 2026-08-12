import requests

url = 'https://pay1.plugnpay.com/payment/pnpremote.cgi'
myobj = {
  'publisher-name': 'XXXXXXXX',
  'mode': 'auth',
  'card-amount': '123.45',
  'card-name': 'John Smith',
  'card-address1': '123 Main St',
  'card-address2': 'Apt 2B',
  'card-city': 'Townsville',
  'card-state': 'NY',
  'card-zip': '12345',
  'card-country': 'US',
  'card-number': 'XXXXXXXXXXXXXXXX',
  'card-exp': '01/25',
  'card-cvv': '123'
}

x = requests.post(url, data = myobj)

print(x.text)
