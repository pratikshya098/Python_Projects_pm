
# 1. IMPORT LIBRARY

import streamlit as st

# 2. APPLICATION TITLE

st.title("French Salary Calculator")
st.write("Gross to Net Salary - France 2026")

# 3. CONSTANTS

PMSS = 4005
PASS = 48060

# 4. BASIC USER INPUTS

salary_period = st.radio(
    "Salary period",
    ["Annual", "Monthly"]
)

if salary_period == "Annual":
    annual_gross = st.number_input(
        "Annual gross salary (EUR)",
        min_value=0.0,
        value=67000.0
    )
    monthly_gross = round(annual_gross / 12, 2)

else:
    monthly_gross = st.number_input(
        "Monthly gross salary (EUR)",
        min_value=0.0,
        value=4000.0
    )
    annual_gross = monthly_gross * 12

employee_status = st.radio(
    "Employee status",
    ["Cadre", "Non-cadre"]
)

tax_rate = st.number_input(
    "Income tax rate (%)",
    min_value=0.0,
    max_value=100.0,
    value=6.5
)

transport_cost = st.number_input(
    "Monthly transport subscription (EUR)",
    min_value=0.0,
    value=0.0
)

# 5. ADVANCED INPUTS

with st.expander("Advanced employer settings"):

    employer_mutuelle = st.number_input(
        "Employer mutuelle (EUR/month)",
        min_value=0.0,
        value=98.0
    )

    employer_prevoyance = st.number_input(
        "Employer prevoyance (EUR/month)",
        min_value=0.0,
        value=101.36
    )

    employee_mutuelle = st.number_input(
        "Deductible employee mutuelle (EUR/month)",
        min_value=0.0,
        value=0.0
    )

    transport_rate = st.number_input(
        "Transport reimbursement (%)",
        min_value=50.0,
        max_value=75.0,
        value=50.0
    )

    other_deductions = st.number_input(
        "Other deductions (EUR/month)",
        min_value=0.0,
        value=0.0
    )

    st.caption(
        "Insurance values are illustrative. "
        "Replace them with your employer's amounts."
    )

# 6. SALARY TRANCHES

tranche_1 = min(monthly_gross, PMSS)

tranche_2 = max(
    0, min(monthly_gross, 8 * PMSS) - PMSS
)

# 7. SOCIAL SECURITY CONTRIBUTIONS

vieillesse_plafonnee = round(
    tranche_1 * 0.069, 2
)

vieillesse_deplafonnee = round(
    monthly_gross * 0.004, 2
)

# 8. COMPLEMENTARY PENSION

retraite_t1 = round(
    tranche_1 * 0.0401, 2
)

retraite_t2 = round(
    tranche_2 * 0.0972, 2
)

# 9. CET CONTRIBUTION

if monthly_gross > PMSS:
    cet = round(
        (tranche_1 + tranche_2) * 0.0014, 2
    )
else:
    cet = 0.0

# 10. APEC CONTRIBUTION

if employee_status == "Cadre":
    apec = round(
        min(monthly_gross, 4 * PMSS)
        * 0.00024, 2
    )
else:
    apec = 0.0

# 11. CSG AND CRDS

csg_base = round(
    monthly_gross
    - min(monthly_gross, 4 * PMSS) * 0.0175
    + employer_mutuelle
    + employer_prevoyance,
    2
)

csg_deductible = round(csg_base * 0.068, 2)

csg_crds_non_deductible = round(
    csg_base * 0.029, 2
)

# 12. TOTAL EMPLOYEE CONTRIBUTIONS

social_contributions = round(
    vieillesse_plafonnee
    + vieillesse_deplafonnee
    + retraite_t1
    + retraite_t2
    + cet
    + apec
    + csg_deductible
    + csg_crds_non_deductible
    + employee_mutuelle,
    2
)

# 13. TRANSPORT REIMBURSEMENT

transport_reimbursement = round(
    transport_cost * transport_rate / 100, 2
)

# 14. NET SALARY BEFORE TAX

net_before_tax = round(
    monthly_gross
    - social_contributions
    + transport_reimbursement
    - other_deductions,
    2
)

# 15. TAXABLE INCOME

net_taxable = round(
    monthly_gross
    - social_contributions
    + csg_crds_non_deductible
    + employer_mutuelle,
    2
)

# 16. INCOME TAX

income_tax = round(
    max(0, net_taxable) * tax_rate / 100, 2
)

# 17. FINAL SALARY

net_after_tax = round(
    net_before_tax - income_tax, 2
)

annual_net = net_after_tax * 12

# 18. DISPLAY RESULTS

st.header("Salary Breakdown")

st.metric(
    "Monthly take-home salary",
    f"{net_after_tax:,.2f} EUR"
)

st.write("Monthly gross salary:",
         monthly_gross, "EUR")

st.write("Total social contributions:",
         social_contributions, "EUR")

st.write("Transport reimbursement:",
         transport_reimbursement, "EUR")

st.write("Net salary before tax:",
         net_before_tax, "EUR")

st.write("Net taxable income:",
         net_taxable, "EUR")

st.write("Income tax:",
         income_tax, "EUR")

st.write("Annual gross salary:",
         round(annual_gross, 2), "EUR")

st.metric(
    "Projected annual take-home",
    f"{annual_net:,.2f} EUR"
)

# 19. DETAILED CONTRIBUTIONS

with st.expander("Detailed social contributions"):

    st.write("Vieillesse plafonnee:",
             vieillesse_plafonnee)

    st.write("Vieillesse deplafonnee:",
             vieillesse_deplafonnee)

    st.write("Retraite tranche 1:", retraite_t1)
    st.write("Retraite tranche 2:", retraite_t2)
    st.write("CET:", cet)
    st.write("APEC:", apec)
    st.write("CSG deductible:", csg_deductible)

    st.write("CSG/CRDS non deductible:",
             csg_crds_non_deductible)

    st.write("Employee mutuelle:",
             employee_mutuelle)

# 20. DISCLAIMER

st.caption(
    "Indicative 2026 French payroll estimate. "
    "Assumes regular full-time employment, "
    "12 monthly payments and standard contribution "
    "rates. Special exemptions and payroll "
    "regularisations are not included."
)
