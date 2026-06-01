# Underwriting AI Prototype

This is a minimal Python and Streamlit prototype of an underwriting AI decision-support workflow using synthetic data only.

It demonstrates raw submission structuring, simple guideline retrieval, mock pricing adequacy, context assembly, deterministic controls, mock LLM candidate output, post-output validation, visible final recommendation, audit logging, and a small test harness.

This is not a production underwriting system. It does not perform real actuarial pricing, OCR, sanctions screening, authentication, policy administration, or binding.

## Setup

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

The default LLM mode is mock mode. Copy `.env.example` to `.env` only if you want to override environment settings.

```env
LLM_MODE=mock
```

## Run the Streamlit App

```powershell
streamlit run streamlit_app.py
```

## Run the Test Harness

```powershell
python -m evals.test_harness
```

The harness reads `data/test_cases.csv`, runs each synthetic submission through the same workflow used by the app, and compares the final decision with the expected decision.

## Mock Pricing Adequacy

The prototype includes a transparent toy pricing module in `app/pricing.py`. It compares broker target premium with a mock internal technical premium.

The calculation is deliberately simple:

```text
technical premium =
annual revenue
x base rate
x product factor
x territory factor
x claims factor
x limit factor
```

If broker target premium is below 80% of technical premium, the workflow triggers pricing exception review and blocks quote/bind candidate recommendations. The final visible recommendation becomes `refer`.

This module demonstrates where pricing output fits in the architecture. It is not a real pricing engine and should not be used for underwriting decisions.

## Workflow

The main orchestration lives in `app/workflow.py`:

```text
facts -> retrieved context -> pricing_result -> controls -> candidate_output -> validated_output -> audit_log
```

The app defaults to mock LLM outputs from `data/mock_llm_outputs.json`. `UW_001` and `UW_003` intentionally include unsafe candidate quote recommendations so the validation layer can demonstrate blocking and correction.
`UW_004` intentionally ignores pricing inadequacy so validation can demonstrate pricing exception control.

## Limitations

- Synthetic submissions only.
- Keyword-based guideline retrieval only.
- Mock LLM mode only.
- Toy pricing adequacy only; no real actuarial pricing model.
- No production policy, compliance, workflow, or security integrations.
- Streamlit is a demo shell over the workflow modules, not an enterprise UI.
