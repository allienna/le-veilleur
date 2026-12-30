# Régie contract — copies

`run.schema.json`, `llm_call.schema.json` and `envelope/` are copied as they are from the régie's
contract, which lives in another repository and cannot be imported: it is a protocol, not a
package. The tests validate every event Le Veilleur emits against the two schemas, and replay the
envelope cases against `minion/events/envelope.py`.

Never edit them here. When the contract changes, copy the files again and make the tests pass.
