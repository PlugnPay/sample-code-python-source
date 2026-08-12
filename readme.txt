PlugnPay Python API Sample Code

****************************************************************************
** This code is NOT officially supported by Plug 'n Pay Technologies Inc. **
****************************************************************************

You will need to understand the 'Remote Client Specification' documentation
in order to use this module.  It is located in the 'Documentation/FAQ' section
of the admin area.

Requirements:
  -- Python 2.7 or newer 
  -- These libraries installed: httplib, urllib, urlparse
     (install any missing libraries with "pip install [library_name]")

  Be sure you have everything you need, before utlizing this code.

Please test your Python setup prior to using this module.

There are two methods for using this script.
  1. Post directly to it from an HTML form.
  2. Can be evaluated by another PHP script including it.

Troubleshooting:

Check the uploaded file's permissions:
-- .py files should be chmod 755
   (read/write/execute by owner, read/execute by all others)
-- .html files should be chmod 644
   (read/write by owner, read only by all others)

When processing a transaction and it fails, there should be a PnP generated error
message in the response string.  This would tell the you why PnP could not process
the order.  If the response string is blank, then you should check your connection.


If you get a blank response there is most likely a firewall which is internal to
your server/network which is preventing python from contacting our servers.

If this still hasn't fixed the issue, here are a few other suggestions.  You may want
to check the following:

  * Ensure Python has been fully patched/updated
  * Ensure the minimum Python version is being used
  * Ensure you have all the required Python libraries installed
  * Ensure you don't have a syntax error in your Python code
  * Check to see if your SSL is working and updated with the latest certificates.
  * Your PlugnPay account's username & remote client password are accurate.
  * Your PlugnPay account is actually 'Live' to process real credit card transactions
  * You have properly set up your PlugnPay account via your admin area, including setting
    all your Fraud settings & make sure your account is 'Live'.
  * If you are trying to use our test card, ensure Testing Mode is enabled in your account
    and that you are sending all of the required info for our test card.
  * If you are trying to do so mode other then 'auth', that you registered your server's IP
    address in your PnP account's Security Administration area & that you are passing your
    correct PnP remote client password in the 'publisher-password' field.
  * If trying to process electronic checks, make sure you have an proper ACH/eCheck
    merchant account setup with PlugnPay before starting to asking for/accept check payments.

Also, realize that this code itself is not very complex, and practically every person
that has contacted us about errors found that some other code not associated with this
contribution was responsible, or because their implementation was not properly set
up or working.  Do your own debugging before contacting anyone for assistance.


Notes:

  12/18/2019
    Initial release of sample Python API source code

