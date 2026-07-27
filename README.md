# Tourism Invoice Control and Booking Reconciliation — RPA Case Study

> A sanitised case study of an end-to-end UiPath workflow for tourism invoice control, booking reconciliation and commercial-rule validation.

![Documentation](https://img.shields.io/badge/type-documentation-24557a)
![Sanitised Case Study](https://img.shields.io/badge/data-sanitised-2f6f4e)
![Human in the Loop](https://img.shields.io/badge/validation-human--in--the--loop-795548)
![UiPath](https://img.shields.io/badge/workflow-UiPath-f05a28)

## Case-study status

| Item | Status |
| --- | --- |
| Public repository type | Sanitised documentary case study |
| Production code included | No |
| Production data included | No |
| Synthetic examples included | Yes |
| Human validation required | Yes |

## Executive summary

This case study documents an end-to-end UiPath workflow that structures recurring checks across invoice, reservation, voucher and hotel commercial-rule information. Its supported operational scope covers 40 hotels and the four agencies Sunline, Suncani, Taurus and Oasis Tours. The workflow is generally run approximately every 15 days, with exception review and human validation completed before final reports are delivered.

The repository explains the business process, logical architecture, control approach and lessons learned. It is not the production automation package and contains no production workflow or operational data.

## Business context

Tourism invoice control requires consistent comparison of records that may originate from different operational sources. Depending on the case, the control process can involve invoice and booking information, vouchers, stay dates, room configuration, occupancy, meal plans, rates, discounts, supplements and other commercial conditions.

The documented workflow helps organise these comparisons into traceable stages while keeping accountable review with a person. See [Business context](docs/business-context.md) for the scope and boundaries.

## The problem

Information arrives from several operational sources, and commercial rules can vary by hotel and validity period. Manual control therefore involves repeated matching and rule checks. Missing, incomplete or ambiguous information must be surfaced rather than silently accepted, but manual review can be time-consuming and difficult to trace across a large seasonal scope.

## My responsibility

Ahmed Aziz Mhiri is the sole individual contributor responsible for analysing the process, structuring the business rules, designing and operating the workflow, reviewing exceptions and delivering validated control outputs.

## End-to-end workflow

The documented workflow comprises:

1. Input preparation
2. Invoice and reservation ingestion
3. Booking and voucher matching
4. Stay and room-condition validation
5. Commercial-rule application
6. Exception identification
7. Structured output generation
8. Human review
9. Final report delivery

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
    E -. uncertain result .-> J[Manual review]
    J --> F
```

The source diagram and its explanation are available in [Workflow architecture](docs/workflow-architecture.md) and [end-to-end workflow diagram](diagrams/end-to-end-workflow.mmd).

## Business-rule model

Contracts and commercial conditions are transformed into structured, machine-readable rules. Generic categories include validity periods, room types, occupancy, meal plans, supplements, discounts, restrictions, minimum stays, stop-sale conditions and exceptions. This public case study does not reproduce real commercial values or the complete production schema.

See [Business-rule model](docs/business-rules-model.md) and the deliberately simplified [synthetic commercial rules](examples/fictional-commercial-rules.json).

## Human-in-the-loop validation

Uncertain matches and missing data are flagged. Ambiguous room, supplement or calculation detections are routed for review, and final delivery requires human validation. The automation supports operational control; it does not replace accountable review. The [exception-management](docs/exception-management.md) and [validation-strategy](docs/validation-strategy.md) documents describe this approach.

## Verified operational scope

| Indicator | Verified scope |
| --- | --- |
| Workflow | One end-to-end UiPath workflow |
| Hotels supported | 40 |
| Agencies supported | Sunline, Suncani, Taurus and Oasis Tours |
| Working volume | Minimum working batch of approximately 20 invoice or reservation records per hotel |
| Typical execution frequency | Approximately every 15 days |
| Previous comparison scope | One month, one hotel and one agency in approximately four working days |
| Current comparison scope | One full season across all supported hotels and agencies in approximately seven days |
| Final validation | Human review before report delivery |

These figures describe the verified operational scope. They are not an accuracy rate, financial saving, return-on-investment calculation or guarantee of identical performance in another environment.

## Deliverables

Verified deliverable categories include:

- structured business-rule representations;
- reconciliation outputs;
- exception reports;
- control reports;
- reviewable HTML outputs;
- process documentation.

## Tools and methods

- UiPath
- Microsoft Excel
- JSON
- Python
- HTML reporting
- Process mapping
- Business-rule modelling
- Data validation
- Exception management
- Operational reporting

## Repository contents

| Path | Purpose |
| --- | --- |
| `docs/` | Business context, logical architecture, rules, exceptions, validation, confidentiality and learnings |
| `diagrams/` | Mermaid sources for the workflow, process comparison and validation decisions |
| `examples/` | Small, invented records and an accessible sample report |
| `scripts/` | Standard-library preventive repository validation |
| `.github/workflows/` | Pull-request and main-branch documentation checks |
| `.github/ISSUE_TEMPLATE/` | Safe documentation-improvement intake |
| Root governance files | Security, contribution, notice and ignore guidance |

## Synthetic demonstration

The [synthetic examples](examples/README.md) are invented solely to explain case-study concepts. They do not reproduce production formats, logic or values and are not derived from Sunshine Holiday Group records.

## Confidentiality

Production workflows, operational records, hotel contracts, commercial values, personal data, credentials, internal reports and source documents are excluded. Do not submit confidential material through issues or pull requests. Read the complete [confidentiality policy](docs/confidentiality.md) and [security guidance](SECURITY.md).

## Limitations

- Production workflow files are not public.
- Actual business rules are not public.
- Synthetic examples are deliberately simplified.
- Results depend on source quality and rule coverage.
- Uncertain detections require human review.
- This repository is not a reusable production automation package.

Further context is in [Limitations and learnings](docs/limitations-and-learnings.md).

## What I learned

The work reinforced that sound automation starts with process understanding and explicit business rules. Reliable control also depends on exception handling, source-data quality, traceability and a deliberate balance between automation and human accountability.

## Contact

Ahmed Aziz Mhiri  
[LinkedIn](https://www.linkedin.com/in/ahmed-aziz-mhiri/)  
[Email](mailto:mhiriaziz13@gmail.com)
