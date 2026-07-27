# Workflow architecture

This document describes the logical architecture of the case study. It is not a production design specification and does not disclose UiPath activities, selectors, system locations or operational configurations.

## Layers

| Layer | Responsibility |
| --- | --- |
| Input | Receives prepared invoice, reservation, voucher and rule information |
| Preparation | Normalises required fields and records data-quality issues |
| Matching | Relates booking, voucher and invoice records using available identifiers |
| Rule validation | Evaluates stay, room and generic commercial conditions |
| Exception | Classifies missing, conflicting or uncertain results |
| Reporting | Produces structured, reviewable control outputs |
| Human review | Resolves uncertainty and validates outputs before delivery |

## End-to-end flow

```mermaid
flowchart LR
    A[Input sources] --> B[Preparation]
    B --> C[Booking and voucher matching]
    C --> D[Stay and room validation]
    D --> E[Commercial-rule validation]
    E --> F[Exception classification]
    F --> G[Structured reporting]
    G --> H[Human review]
    H --> I[Final output]
    E -. uncertain validation .-> J[Manual review]
    J --> F
```

The main path moves from prepared inputs to a validated report. A separate uncertainty path ensures ambiguous results reach manual review instead of being silently accepted. The standalone source is in [end-to-end-workflow.mmd](../diagrams/end-to-end-workflow.mmd).

## Control boundaries

Each layer passes structured results to the next layer so that decisions can be traced. Final output is conditional on human review. Logical separation also makes synthetic regression scenarios possible without publishing production data or code.
