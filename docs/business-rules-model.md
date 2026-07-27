# Business-rule model

Commercial language must be formalised before it can be checked consistently. The production rule representation is confidential; this document presents only a generic, deliberately incomplete model.

## Generic rule elements

- **Identifier:** a fictional reference that distinguishes the rule.
- **Validity period:** the dates for which a rule may be considered.
- **Conditions:** room, occupancy, meal-plan or stay characteristics.
- **Calculation parameters:** abstract inputs used by a calculation; no real values appear here.
- **Precedence:** which rule is considered first when multiple rules could apply.
- **Cumulability:** whether a rule can coexist with another rule.
- **Exceptions:** conditions that interrupt normal evaluation.
- **Validation status:** whether the rule is ready, incomplete or requires review.
- **Source traceability:** a safe documentary reference in production, excluded from this repository.

## Invented schema fragment

```json
{
  "rule_id": "DEMO-RULE-001",
  "hotel": "Demo Hotel Alpha",
  "validity": {
    "from": "2030-05-01",
    "to": "2030-05-31"
  },
  "conditions": {
    "room_type": "Demo Room Type A",
    "meal_plan": "Demo Meal Plan"
  },
  "precedence": 1,
  "cumulative": false,
  "validation_status": "synthetic_example"
}
```

This fragment does not recreate the complete production contract schema or a real calculation. The fuller [fictional commercial-rules example](../examples/fictional-commercial-rules.json) remains intentionally simple.

## Evaluation principles

Rules should be evaluated only when required fields and validity conditions are available. Conflicts, incomplete conditions and uncertain classifications become exceptions. Precedence and cumulability must remain explicit so reviewers can understand why a rule was selected.
