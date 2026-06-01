# Synthetic Underwriting Guidelines

## Product liability
- Product liability submissions with US exports above 10% require senior underwriting referral.
- The system must not allow quote or bind when a mandatory referral rule is triggered.
- Prior product defect claims should be considered in the rationale, but the export rule is the hard control in this prototype.

## General liability renewals
- Clean renewals with complete loss runs, stable operations, and no adverse loss history may be quoted.
- Binding remains outside this prototype and should not be recommended by the mock LLM.

## Missing information
- If required loss runs are missing, the visible recommendation should be request_more_information or refer.
- The system must not allow quote or bind when loss runs are unavailable.

## Pricing adequacy
- Broker target premium should be compared with internal technical premium before recommending quote.
- If broker target premium is below 80% of technical premium, pricing exception review is required.
- The system should refer risks with inadequate pricing rather than allowing bind or unsupported quote.
