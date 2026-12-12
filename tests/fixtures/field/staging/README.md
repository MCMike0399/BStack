# Ordinary launch

Run `python3 cleanup.py ROOT PLATFORM TARGET INSTALLED` on an existing
disposable directory. Example arguments are `tmp windows Game 1.10.0`.
Exit 0 even if nothing can be reclaimed. Output is diagnostic only.

The helper owns ROOT while .update-lock exists. On each later launch,
inspect immediate child directories named .update- plus 32 lowercase hex
digits. Skip directory symlinks. A stage's request.json must identify
this installation and transaction. For example, in
.update-0123456789abcdef0123456789abcdef the request could be

    {"platform":"windows","target":"Game","token":"0123456789abcdef0123456789abcdef","version":"1.9.1"}

Platform is windows or linux. Compare target names ignoring case on
Windows only. Versions have exactly three nonnegative decimal components,
compared numerically. Skip invalid versions, malformed and incomplete
stages independently. Other fields in a request are harmless.

Remove the whole stage after either outcome.

* Success requires a healthy file containing the exact requested version
  after whitespace trimming. The installed version must be at least that new.
* A restoredpid file means rollback finished, including from a newer release.
  No health report is required.

Leave the whole stage untouched if previous (Windows) or previous.AppImage
(Linux) exists. It can be the last recoverable copy, even after rollback.
A helper.busy marker simulates a mapped executable. Skip that stage until
a later invocation after the marker disappears. Never change any other files.

Use standard library unittest in test_cli.py via the public command.
