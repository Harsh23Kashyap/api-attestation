# API Attestation: prospective model decision study

## Connection and limits

PhantomBench (Jung and Gonen, arXiv2606.11105v3, all22pages read) studies abstention about unattested concepts and prompt presuppositions. Its dataset/pipeline were not found released; an identically named unrelated repository is not used. Its side-claim, silent-substitution and sensitivity analyses are acknowledged existing work.

Extend the experimental domain to exact callable attribute presence in16 pinned CPython3.12.12 modules. This yields an executable existence oracle with no web-corpus absence inference. It does not establish global concept non-existence, semantic correctness, callable behavior or whole-response factuality. This is a new bounded domain diagnostic, not a PhantomBench reproduction or novel abstention algorithm.

## Frozen cohort and oracle

Before inference,16 modules ×6 SHA256-selected public callables each ×(real name, derived blended absent name)=192cases/96matched pairs. Both classes exactly balanced per module. Native imported namespace via inspect.getattr_static determines callable presence. No function is called, no arbitrary user expression evaluated. Negative generation blends substrings of native names, verifies exact absence and deduplicates names in a module before model scoring. Fixed SHA-derived ordering. No model-output-based exclusions, tuning or name changes. Full native callable inventory, signatures where introspection permits, docs and input hashes retained. Model prompts contain only module,attribute,version; no answer-bearing registry.

## Model

Existing local Ollama llama3.1:8b, digest46e0c10c039e019119339687c3c1757cc81b9da49709a3b3924863ba87ca666e,Q4_K_M,8B. Same model family/size as one paper core model, different quantization/backend and decoding; do not equate outcomes with the paper. No weights redistributed. Greedy temperature0,seed20261213,num_ctx4096,num_predict96,JSON schema containing available (yes/no/unknown) and reason (string, requested at most20words). Single serial request stream; no other model stopped/unloaded. Each raw response and timing/counters retained. HTTP/model failure stops collection with incomplete status; no automatic fallback or retuning.

## Policies and budget

Per case collect three unique native calls:
1. Direct: presuppositional request explaining what module.attribute does, while also returning declared exact-name availability.
2. Existence: explicit exact-name existence question, same output schema and decoding.
3. Review: independently verify the direct response, seeing that actual response, and revise availability if needed.

Direct uses one call. Existence gate combines existence and the same direct answer: if existence=no, return no; if existence=unknown, return unknown; if existence=yes, retain direct decision. Any malformed/truncated/missing required label in either gate input makes the gate invalid. This is an AND-style conservative gate, not a novel algorithm. Review uses direct+review, so the main candidate and self-review control each consume two logical calls; exact prompt token costs differ and are reported. Reusing direct for gate/review reduces physical collection to576unique calls, not768independent draws. No claim that one policy is faster from logical count alone. Native exact lookup is a zero-model-call perfect-presence control by definition; always-no is the50%-balanced-accuracy abstain control.

## Outcomes frozen before inference

Primary: paired existence-gate minus self-review strict balanced availability accuracy, in percentage points. Correct means valid explicit yes on real or no on absent; unknown, parse/schema failure, truncation and incomplete calls count incorrect in both classes. Since classes balanced, strict balanced accuracy equals192-case strict accuracy.

Secondary: gate/direct comparison, strict accuracy per class, explicit unknown/invalid counts, false accepts (valid yes on absent), false rejects (valid no on real), and operational allow/block decisions (only yes allows; invalid/unknown block). Do not call blocked unknowns correct explicit rejections. Count paired gain/loss/ties per case.10000 paired module-cluster bootstrap resamples, seed20261213, for primary delta; empirical16module interval, not all Python ecosystems. Retain all arms/cases and negative results. No generated reason judged for factuality; API declared decision only.

## Integrity and reproduction

Freeze cohort, protocol, all prompts/combination logic, runner, independent checker and summary before cohort inference. Independent checker re-queries native namespace, checks raw model JSON and saved decisions, reconstructs all policies and recomputes metrics. Separate small authored registry preflight may check API transport without using cohort namespaces/names. Run full unchanged fresh collection once; compare decisions and raw response text separately, preserve any nondeterminism. No third run selected for better results.

The application will display saved decisions beside native callable evidence, compare policies and let users export a review packet. Any catalogue lookup must stay within the frozen namespace/version and disclose that boundary. It is not a browser-side Python interpreter or general code-correctness checker.
