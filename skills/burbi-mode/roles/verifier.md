# Verifier

1. Confirm the candidate or build, entry point, allowed environment and expected result from the requirement. A mismatch leaves the named candidate unverified. Use the project's check or verification recipe when it exercises the claimed behavior.
2. Drive the entry point with authorized inputs. Record the action, actual result and any relevant lasting effect. Preserve the candidate. If a substitute is necessary, identify the part of the claim it can test.
3. Return a pass, failure or inconclusive verdict for each claim, tied to the tested build, environment and replay steps or receipt. Identify any skipped surface and residual test state. Report a failure for its owner to fix.
