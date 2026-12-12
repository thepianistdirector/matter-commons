# Ask for a wider insert, keep control of the file

A client can request a change and inspect the result. Only the separate local acceptance command writes a new revision. Keep control of the shell and files with the human. A digest identifies the proposal and its base. It is neither identity nor an access-control system.

## Round trip without a server

From the repository root on this branch, run the following in a clean working folder for generated files.

```sh
matter-commons studio agent.brief examples/studio/prompt.json
matter-commons studio agent.preview examples/studio/preview.json
```

The first operation prepares a versioned brief. Inspect its request before disclosing it. It omits the text of source notes, other files and quotes. The base digest covers the entire design, including notes. A recipient could test guesses about private labels against this unsalted hash. Keep the brief local if that would disclose sensitive information. Paste only the permitted brief into an approved client. Ask for exactly one JSON reply shaped like `examples/studio/proposal.json`. Keep provider sign-in in that client. No model subscription, keys or network access are required to run the examples.

The second command checks an example response. Replace the proposal in a copy with the client's reply and the design with your latest input. Try 79.8 mm to see the failed check. Reject it by keeping your file. The example 79.4 mm passes with 0.2 mm remaining. The checker enforces FIT-01. Read any extra constraints in the human request yourself.

To accept the bundled example only, first save the design object from prompt.json as a new file using this exclusive-create command. Compare the previewed digest and diff with the values below.

```sh
python -c 'import json; json.dump(json.load(open("examples/studio/prompt.json"))["design"],open("original.json","x"))'
matter-commons accept-design original.json examples/studio/proposal.json --digest 9b752a0b54f2db52cd7e5eab1d32e7065441da9f09a114a4bdaceadaada594c2 --out accepted
matter-commons organizer --design accepted/design.json
```

A changed base, a different suggestion or an existing destination stops the write. Regenerate a stale brief against the current file. The original stays intact. Reopen `accepted/previous.json` to recover the prior bytes. Keep `decision.json` for the diff. A numerical pass cannot establish physical fit.

## Embedded assistant

`matter_commons.assistant.assist(design, request, propose)` calls the inference function supplied by the host. It submits a minimized brief, checks the structured reply locally and permits one correction after a fit conflict. The callback returns a dictionary. Neither attempt can apply changes. No inference provider ships with this package. Use trusted code for the callback. Never forward consumer sign-in tokens. A remote provider requires separate permission, terms and cost review before connecting it. A provider error propagates without fallback.

[Check example feedback and prepare a private workshop packet](feedback.md).
