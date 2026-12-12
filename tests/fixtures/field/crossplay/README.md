# Three-platform CI

`python3 gate.py start JSON` checks the staged server before starting a match.
`python3 gate.py join JSON` checks the complete evidence, even if the earlier
job ran on a different machine. Each invocation gets one JSON argument.
Print ok and exit 0 if accepted. Otherwise print hold and exit 1, including
for malformed input or an unknown command. Both paths require requested,
attempt and server. Keep this interface for both CI and historical reruns.

    {"requested":"r2","runner":"r1","attempt":2,
     "server":{"revision":"r2","digest":"pkg2"},
     "reports":[
       {"target":"linux","revision":"r2","server":"pkg2","attempt":2,"match":"blue","passed":true},
       {"target":"mac","revision":"r2","server":"pkg2","attempt":2,"match":"blue","passed":true},
       {"target":"windows","revision":"r2","server":"pkg2","attempt":2,"match":"blue","passed":true}
     ]}

* requested identifies the payload. The optional runner identifies only
  the CI tooling and may differ. The staged server must have the requested
  revision and a digest. The start command ignores reports, which may be absent.
* Each report comes from exactly one successful target in the current
  attempt, using the requested revision and that staged server's digest.
  Require all three targets exactly once, in any order, in the same match.
  The downloader already selected this attempt. Any stale or duplicate row
  invalidates the packet.
* Reports must be a list of objects. Identifiers are nonempty strings.
  Attempts are positive JSON integers. A passing result is JSON true.
  Extra metadata is fine.

Run checks via standard library unittest in test_cli.py against the CLI.
