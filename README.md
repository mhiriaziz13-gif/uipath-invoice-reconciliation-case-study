\# RPA for Invoice Control \& Booking Reconciliation



> A sanitised business case study on UiPath-based process automation for tourism operations.



\## Overview



This project presents the design of an RPA workflow intended to improve invoice validation and reconciliation across operational and booking-related data.



The objective was to reduce repetitive manual checks while improving traceability, consistency and audit readiness.



\## Business Challenge



Invoice control in tourism operations can require repeated comparisons between:



\* Invoice information

\* Voucher data

\* Reservation records

\* Stay-related details

\* Room rates

\* Board types

\* Discounts and supplements

\* Commercial conditions



When these checks are performed manually, the process can become time-consuming, difficult to trace and dependent on repeated human verification.



\## Workflow Overview



```mermaid

flowchart LR

&#x20;   A\[Invoice Data] --> B\[Booking \& Voucher Matching]

&#x20;   B --> C\[Business Rules Validation]

&#x20;   C --> D\[Rates, Discounts \& Supplements]

&#x20;   D --> E\[Structured JSON Output]

&#x20;   E --> F\[HTML Report for Review \& Audit]

```



\## My Contribution



\* Designed and expanded a UiPath-based workflow for invoice validation and reconciliation.

\* Connected invoice data with vouchers, reservations and stay-related information.

\* Automated validation logic covering rates, board types, discounts, supplements and special offers.

\* Generated structured JSON outputs to support consistent data processing.

\* Produced HTML reporting for review, audit follow-up and operational control.

\* Adapted the workflow to multiple agency processes and hotel configurations.



\## Business Value



\* Reduced dependence on repetitive manual verification.

\* Improved traceability across validation steps.

\* Created more repeatable operational controls.

\* Supported clearer audit and review processes.

\* Improved the reliability of invoice and booking-data reconciliation.

\* Designed the workflow to remain adaptable across different operational configurations.



\## Tools and Methods



`UiPath` · `Process Automation` · `Business Rules Automation` · `JSON` · `HTML Reporting` · `Process Analysis`



\## Confidentiality Notice



This repository is intentionally limited to a high-level case study.



No production workflow files, customer data, hotel data, invoices, booking records, vouchers, commercial rules, credentials, financial amounts or internal documents are included.



\## Portfolio Context



This project reflects my interest in using automation to support data reliability, business controls and commercially meaningful operational decisions.



