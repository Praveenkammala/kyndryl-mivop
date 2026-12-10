# Business Value Methodology — Kyndryl MIVOP

MIVOP enforces strict financial transparency. It **never** invents customer labor rates, MSU costs, or fabricated savings.

## 1. Explicit Formulas
- **Annual Labor Savings**:
  $$\text{Annual Labor Savings} = (\text{Hours Saved per Month} \times 12) \times \text{Fully Loaded Hourly Labor Rate}$$
- **Annual Infrastructure Savings**:
  $$\text{Annual Infra Savings} = (\text{MSU Saved per Month} \times 12) \times \text{Monthly MSU Unit Cost}$$
- **Total Annual Business Value**:
  $$\text{Total Annual Value} = \text{Annual Labor Savings} + \text{Annual Infra Savings}$$

## 2. Missing Input Guard
If `labor_rate_hourly` or `msu_monthly_cost` is not provided for a tenant, MIVOP sets `insufficient_data = true` and displays **`Insufficient data to calculate`** along with the exact missing input field names.

## 3. Value Classification
- **Measured Savings**: Linked to human-approved findings or controlled impact measurements.
- **Modelled Estimate**: Calculated from operational baselines and configured unit cost assumptions.
- **Hypothetical Opportunity**: Early-stage optimization candidates pending baseline validation.
