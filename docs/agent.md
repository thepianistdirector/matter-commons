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

## Local API and MCP

Use `from matter_commons.api import request` in a trusted application. Pass a JSON-compatible dictionary with `version` 1, `operation` and `inputs`. A response carries version 1 and either a result or an input error. A valid result may describe a failed check. Always inspect the verdict. No web listener is required.

For a compatible local client, install this branch with `python -m pip install -e '.[mcp]'`. Use the installed `matter-commons-mcp` command as a stdio server. The client owns its sign-in. It sends each tool the same input dictionary inside `inputs`. No tool reads a path, writes an export, accepts changes or transmits a quote. Approval of text sent to an external model is separate from local tool access.

| Operation | Input example under examples/studio | Outcome |
| --- | --- | --- |
| design.compare | compare.json | One conflicting and one passing width |
| fit.check | accepted.json | Computed width margin |
| fit.reconcile | feedback.json | Conflicting synthetic observation |
| quote.draft | offers.json | Two feasible options and no selection |
| agent.brief | prompt.json | Revision and minimized constraints |
| agent.preview | preview.json | Diff and proposal digest |

Try comparing these options, then ask the client for a revised width and preview the result. Keep control of file creation in the CLI. The SDK integration test exercises all six tools through a local process. Client-specific UI support for Codex, Claude Code, Antigravity or T3 Code is unverified. The examples work without a client or provider.
