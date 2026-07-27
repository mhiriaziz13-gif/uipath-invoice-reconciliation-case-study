# Validation strategy

Validation combines structured checks with accountable review. It does not assume that every source record or commercial condition is complete.

## Validation layers

1. **Schema validation** checks that a record can be interpreted structurally.
2. **Required-field validation** identifies absent identifiers, dates or control fields.
3. **Relationship checks** connect invoices, bookings and vouchers where evidence permits.
4. **Rule checks** evaluate applicable generic commercial conditions.
5. **Consistency checks** compare dates, room, occupancy, meal-plan and related information.
6. **Exception review** routes missing, conflicting or uncertain results to a person.
7. **Final human approval** confirms outputs before report delivery.

## Synthetic regression scenarios

Small fictional scenarios can exercise expected passes, missing records, mismatches, conflicting rules and review-required paths. These scenarios support documentation and regression thinking without exposing production formats or values. No production test-coverage percentage is claimed.

## Repository validation

The repository includes a preventive guard that checks file types, example notices, links and common secret patterns. Passing that automated check does not guarantee that all confidential information is absent; manual review remains required before publication.

The validation decision source is available in [validation-decision-flow.mmd](../diagrams/validation-decision-flow.mmd).
