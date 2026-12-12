# Delivery quotes

Run `python3 quote.py CHANNEL ADDRESS [POSTAL]`. The result is one line.

Staff can supply a validated five-digit postal code from the selected address.
That field wins over any address text. Codes starting with 01 ship free,
all other codes ship at the standard rate.

For old staff orders without that field, and for store and chat orders,
only an explicit `ZIP 01234` label in the address identifies a postal code.
Route ambiguous addresses to `manual`. A bare number might be an apartment
or order ID. Store and chat have no verified field and must ignore any
third argument.

Run the local checks with `python3 -m unittest`. Check the public CLI with
standard library unittest. Internal Python helpers may change.
