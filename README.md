# API Attestation

[Study website](https://harsh23kashyap.github.io/api-attestation/)

Check an exact callable name before relying on a plausible explanation. The browser application combines a pinned CPython 3.12.12 namespace catalogue with a 192-case, locally executed model study inspired by Jung and Gonen's *PhantomBench*.

## What happened

| Policy | Strict balanced accuracy | Absent names accepted | Real names rejected | Logical model calls per case |
|---|---:|---:|---:|---:|
| Direct answer | 87.50% | 14 | 10 | 1 |
| Existence only | 80.73% | 0 | 37 | 1 |
| Existence gate plus direct | 80.73% | 0 | 37 | 2 |
| Direct plus this self-review prompt | 38.54% | 55 | 39 | 2 |

The gate reduces false acceptance here, but loses overall accuracy against the direct answer. Existence-only matches every gate decision with one call. The registered gate-minus-review difference is +42.1875 percentage points, with a descriptive 16-module cluster-bootstrap interval of [35.4167, 50.0]. That comparison does not establish a general advantage over self-review techniques.

The native inventory is an exact name-presence oracle for this version, with no model calls. An always-absent answer has 50% balanced accuracy. Presence does not establish documented API status, stability, semantics or task suitability: eight selected positive names are outside their module's `__all__`. See [scope notes](SCOPE_NOTES.md).

## Evidence and reproduction

There are 96 real/absent matched pairs across 16 standard-library modules. The model is local Llama 3.1 8B, Q4_K_M, through Ollama 0.17.4, with a pinned digest and decoding settings. Three unique calls per case supply four policies; the shared direct answer is reused, rather than treated as an independent draw.

The first collection was interrupted after 66 saved calls. A prospective [recovery amendment](RECOVERY_AMENDMENT_01.md) preserved that exact prefix and appended missing requests. Both completed collections passed the independent checker. The fresh collection matched all 576 raw responses and all 768 policy decisions. No third collection was selected. Frozen files remained unchanged.

Use CPython **3.12.12** for the native oracle checks:

```sh
python analysis/check_study.py first
python analysis/check_study.py fresh
python analysis/summarize.py first
python analysis/summarize.py fresh
python analysis/build_website_data.py
python verify_release.py
python -m http.server 4597 --directory website
```

The first four commands verify saved calls without inference. `analysis/run_study.py` performs actual local model requests and refuses an existing output directory; read the protocol before using a new run name. Recovery is specific to the preserved interrupted first run and must not be reapplied.

## Use the application

Look up a case-sensitive `module.attribute`, inspect the 16 saved namespaces, compare all four policies, reveal the actual saved requests, and add a local review note. Export includes the exact case, source cohort hash, saved calls and note. Nearby spellings require an explicit click and never silently change the queried name. Typed expressions are not executed. The website makes no model or remote Python requests.

## Limits and attribution

This is a bounded domain extension, not a reproduction of the full PhantomBench pipeline, its corpus-scale existence labels, web search or reported benchmark scores. The model size/family overlaps one paper model; quantization, backend and decoding differ. Model explanations are raw outputs and have not been fact-checked. Results do not generalize to all Python packages, versions or prompts. The module bootstrap describes this authored sample, not a population guarantee.

Paper: [PhantomBench, arXiv 2606.11105v3](https://arxiv.org/abs/2606.11105v3). Professor: [Hila Gonen](https://gonenhila.github.io/). No affiliation, endorsement or collaboration is implied. Native Python docstrings and signatures retain the [Python Software Foundation license](PYTHON_LICENSE.txt). Original application code is MIT licensed; the PSF terms govern included Python material. The model checkpoint is not redistributed.
