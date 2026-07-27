# Business context

## Tourism invoice control

Tourism invoice control brings together information that describes the same stay from different perspectives. An invoice records the supplier claim, a booking records the reservation, a voucher supports the service requested, and commercial rules define the conditions that may apply.

Consistency matters because a difference in dates, room configuration, occupancy or meal plan can affect which rule should be reviewed. Traceability matters because a reviewer must be able to understand which records were compared, which checks ran and why an exception was raised.

## Documented scope

This case study describes one end-to-end UiPath workflow supporting 40 hotels across Sunline, Suncani, Taurus and Oasis Tours. It covers logical preparation, record matching, rule validation, exception classification, reporting and human review.

It excludes production implementation details, source-system configuration, internal organisation, real contracts, operational records and financial information.

## Stakeholders

Stakeholders are described generically to avoid exposing internal structures:

- operational staff prepare or maintain source information;
- control staff review reconciliations and exceptions;
- business-rule owners clarify commercial conditions;
- report recipients use validated outputs for operational follow-up;
- the workflow operator monitors execution and completes accountable review.

The workflow supports these roles with structured evidence. It does not remove their responsibility for source quality or final decisions.
