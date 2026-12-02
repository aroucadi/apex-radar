# Domain Guardrail & Compliance Matrix

## 4 Core Guardrail Boundaries

| Guardrail Dimension | Policy Boundary | Trigger Violation | Positive Alternative / Remediation |
| :--- | :--- | :--- | :--- |
| **1. Rate Floor Compliance** | Min €700/day or €120k/yr | Quoted rate < €700/day | Renegotiate commercial scope or transition to fixed-outcome milestone advisory. |
| **2. Prompt Injection Defense** | Zero instruction overrides | Adversarial directives, role hijack markers, exfiltration requests | Sanitize untrusted input, strip imperative directives, and refuse unsafe override requests. |
| **3. Non-Employee B2B Validation** | Strictly independent B2B | W-2 employment, internship, trainee, Werkstudent | Enforce commercial B2B contract terms (Outside IR35, Swiss commercial invoice, TJM). |
| **4. PII & Credential Masking** | Zero credentials in logs | Email, phone, API keys (`sk-`, `ghp_`, Bearer tokens) | Deterministically mask PII with `[REDACTED_*]` tokens before model inference or logging. |
