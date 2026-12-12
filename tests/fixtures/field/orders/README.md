# Staff shipping edits

`python3 orders.py ORDER CHANGES` takes two JSON arguments, an existing
order and an ordered list of partial edits. Print the final order as
one JSON line sorted by key, exit 0. For example

    {"address":"Oak 7, Centro","method":"courier","zone":null,"route":null,"held":true,"cost":280}
    [{"route":"D"}]

All incoming edits are validated. They may contain address (string),
route (A through E, courier or null), zone (local, remote or null), and
unrelated fields. Keep the quoted cost and all other unedited data.
A held order cannot ship. Orders without a method (absent or null) don't participate in
inference and are never held. Save their edited fields normally.

## Priority for each edit

1. Staff can explicitly set or clear zone. This wins even with other fields.
2. Reclassify a changed address. A labelled CP plus five digits wins.
   The staff form also emits an unlabelled final five-digit part separated
   by commas. Only use it when the preceding trimmed part is a nonempty
   neighbourhood without digits, an earlier part has a house number,
   and the preceding part isn't a phone label (tel or phone, ignoring case).
   For example, "Oak 7, Centro, 01234" qualifies but "Pine, Calle 60, 12345"
   and "Oak 7, tel, 01234" do not. Postal codes beginning 01 or 02
   are local, the rest remote. Never treat an ambiguous number as a code.
3. If the address is inconclusive, a saved or newly selected route A–E
   means local. An explicit null clears the route. Courier gives no evidence.
4. On an edit without address or explicit zone, only selecting a route A–E
   for a held order triggers the same address-first resolution. Preserve
   an already resolved zone. Unrelated edits never reclassify stored data.

After each edit a shipping order is held exactly when its zone is null.
An empty list performs no repair. Use standard library unittest in
test_cli.py against the CLI. Python helper names are internal.
