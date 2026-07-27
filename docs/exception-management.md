# Exception management

Exceptions make uncertainty visible and support traceable human decisions. They are control outputs, not silent processing failures.

## Generic categories

| Category | Meaning |
| --- | --- |
| Missing source record | An expected input record is unavailable |
| Unmatched booking | No suitable booking relationship is identified |
| Unmatched voucher | No suitable voucher relationship is identified |
| Date mismatch | Relevant stay or service dates are inconsistent |
| Room mismatch | Room information does not align |
| Occupancy mismatch | Adult or child occupancy information differs |
| Meal-plan mismatch | Meal-plan information does not align |
| Rate uncertainty | The applicable rate cannot be determined with confidence |
| Supplement uncertainty | A supplement condition is ambiguous |
| Rule conflict | More than one rule produces an unresolved conflict |
| Incomplete commercial condition | A rule lacks information required for evaluation |
| Manual-review required | Accountable interpretation is needed |

## Severity

- **Informational:** records context without preventing continued review.
- **Review required:** requires a person to confirm or correct the result.
- **Blocking:** prevents final acceptance until the issue is resolved.

No production thresholds are published. Severity depends on the nature of the missing evidence and the ability to validate the outcome.

## Review lifecycle

An exception records its category, affected check, explanation and review state. A reviewer examines the available evidence, documents the decision and either clears the item or leaves it blocking. Final report delivery occurs only after the required human validation.
