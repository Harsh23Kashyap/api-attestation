# Recovery amendment 1: interrupted first collection

Recorded before any saved cohort outcome was inspected or scored. The original protocol and nine frozen files remain unchanged.

The owned first process PID71717 no longer existed when inspected. Its call log contained66complete newline-delimited records,22complete cases, with no COMPLETE.json or STOPPED.json. The local Ollama endpoint refused connections. No process or response establishes the reason for termination; do not label it a caught HTTP/model error or a completed run.

Preserve the exact66-call prefix in results/interruption-01/preserved-prefix.jsonl, SHA256a59637481a55c1cc28632ce84decb8f40bb91f53a0362f34c917c7a058d8d522. Do not replay or replace any completed call. Re-start the existing local model service, verify the identical pinned model digest, and append only the missing case/arm keys in the original order with the original prompts and parameters. A key-order mismatch stops recovery. A new model/HTTP failure stops collection without fallback. No third run or parameter tuning is authorized by this amendment.

The completed first collection, if achieved, must be described as interrupted and recovered, not uninterrupted. Run the original independent checker after the full576-call completion gate. Then execute exactly one unchanged fresh full collection and compare all decisions and response texts, retaining nondeterminism. Report this amendment and original interruption alongside any eventual finding. This is a prospective recovery decision made after collection started, not an original preregistration term.
