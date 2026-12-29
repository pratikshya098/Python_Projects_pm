
# ==================================================
# COMPANY PAYROLL MANAGEMENT SYSTEM
# France - Private Sector - 2026
# ==================================================

# 1. IMPORT LIBRARIES

import streamlit as st
import pandas as pd

# 2. APPLICATION CONFIGURATION

st.set_page_config(
    page_title="Company Payroll Management",
    layout="wide"
)

st.title("Company Payroll Management System")
st.write("French Private Sector | 2026")

# 3. FRENCH PAYROLL CONSTANTS

PMSS = 4005

VIEILLESSE_PLAFONNEE = 0.069
VIEILLESSE_DEPLAFONNEE = 0.004

RETRAITE_T1 = 0.0401
RETRAITE_T2 = 0.0972

CET_RATE = 0.0014
APEC_RATE = 0.00024

CSG_DEDUCTIBLE = 0.068
CSG_NON_DEDUCTIBLE = 0.029

CSG_ALLOWANCE = 0.0175

# 4. EURO FORMATTING FUNCTION

def euro(value):
    return f"€{value:,.2f}"


# 5. EMPLOYEE PAYROLL CALCULATION FUNCTION

def calculate_payroll(row):

    # Monthly gross salary

    gross = round(row["annual_gross_eur"] / 12, 2)

    # Salary tranches

    tranche_1 = min(gross, PMSS)

    tranche_2 = max(
        0, min(gross, 8 * PMSS) - PMSS
    )

    # Social security contributions

    vieillesse_plafonnee = round(
        tranche_1 * VIEILLESSE_PLAFONNEE, 2
    )

    vieillesse_deplafonnee = round(
        gross * VIEILLESSE_DEPLAFONNEE, 2
    )

    # Complementary pension contributions

    retraite_t1 = round(
        tranche_1 * RETRAITE_T1, 2
    )

    retraite_t2 = round(
        tranche_2 * RETRAITE_T2, 2
    )

    # CET contribution

    if gross > PMSS:
        cet = round(
            (tranche_1 + tranche_2) * CET_RATE, 2
        )
    else:
        cet = 0.0

    # APEC contribution for Cadre employees

    if row["status"] == "Cadre":
        apec = round(
            min(gross, 4 * PMSS) * APEC_RATE, 2
        )
    else:
        apec = 0.0

    # Employer and employee insurance

    employer_mutuelle = row["employer_mutuelle_eur"]

    employer_prevoyance = row["employer_prevoyance_eur"]

    employee_mutuelle = row["employee_mutuelle_eur"]

    # CSG and CRDS calculation base

    csg_base = round(
        gross
        - min(gross, 4 * PMSS) * CSG_ALLOWANCE
        + employer_mutuelle
        + employer_prevoyance,
        2
    )

    # CSG deductible

    csg_deductible = round(
        csg_base * CSG_DEDUCTIBLE, 2
    )

    # CSG and CRDS non-deductible

    csg_non_deductible = round(
        csg_base * CSG_NON_DEDUCTIBLE, 2
    )

    # Total employee social contributions

    employee_social = round(
        vieillesse_plafonnee
        + vieillesse_deplafonnee
        + retraite_t1
        + retraite_t2
        + cet
        + apec
        + csg_deductible
        + csg_non_deductible
        + employee_mutuelle,
        2
    )

    # Transport reimbursement

    transport_refund = round(
        row["transport_monthly_eur"]
        * row["transport_reimbursement_pct"] / 100,
        2
    )

    # Net taxable income

    net_taxable = round(
        gross
        - employee_social
        + csg_non_deductible
        + employer_mutuelle,
        2
    )

    # Personal income tax withholding

    pas_rate = row["pas_rate_pct"]

    income_tax = round(
        max(0, net_taxable) * pas_rate / 100,
        2
    )

    # Net social salary (simplified estimate)

    net_social = round(
        gross - employee_social, 2
    )

    # Net salary before income tax

    net_before_tax = round(
        gross
        - employee_social
        + transport_refund,
        2
    )

    # Final salary transferred to employee

    net_after_tax = round(
        net_before_tax - income_tax,
        2
    )

    # Estimated employer contributions

    employer_rate = row[
        "employer_social_rate_assumed_pct"
    ]

    employer_contributions = round(
        gross * employer_rate / 100,
        2
    )

    # Total monthly cost to the company

    company_cost = round(
        gross
        + employer_contributions
        + transport_refund,
        2
    )

    # Total contributions and income tax

    total_contributions_and_tax = round(
        employee_social
        + employer_contributions
        + income_tax,
        2
    )

    # Effective percentages

    if gross > 0:

        effective_income_tax = round(
            income_tax / gross * 100, 2
        )

        employee_social_percentage = round(
            employee_social / gross * 100, 2
        )

        total_employee_deduction_percentage = round(
            (employee_social + income_tax)
            / gross * 100,
            2
        )

    else:

        effective_income_tax = 0.0
        employee_social_percentage = 0.0
        total_employee_deduction_percentage = 0.0

    # Return all calculated results

    return pd.Series({

        "monthly_gross": gross,

        "tranche_1": tranche_1,
        "tranche_2": tranche_2,

        "vieillesse_plafonnee": vieillesse_plafonnee,
        "vieillesse_deplafonnee": vieillesse_deplafonnee,

        "retraite_t1": retraite_t1,
        "retraite_t2": retraite_t2,

        "cet": cet,
        "apec": apec,

        "csg_base": csg_base,
        "csg_deductible": csg_deductible,
        "csg_non_deductible": csg_non_deductible,

        "employee_social": employee_social,

        "transport_refund": transport_refund,

        "net_social": net_social,
        "net_taxable": net_taxable,

        "net_before_tax": net_before_tax,
        "income_tax": income_tax,
        "net_after_tax": net_after_tax,

        "employer_contributions": employer_contributions,

        "company_cost": company_cost,

        "total_contributions_and_tax":
            total_contributions_and_tax,

        "effective_income_tax":
            effective_income_tax,

        "employee_social_percentage":
            employee_social_percentage,

        "total_employee_deduction_percentage":
            total_employee_deduction_percentage,

        "annual_net_salary": net_after_tax * 12,

        "annual_income_tax": income_tax * 12,

        "annual_company_cost": company_cost * 12

    })


# ==================================================
# 6. UPLOAD EMPLOYEE DATABASE
# ==================================================

uploaded_file = st.file_uploader(
    "Upload Employee Database (CSV)",
    type=["csv"]
)

if uploaded_file is None:

    st.info(
        "Please upload french_payroll_50_employees.csv"
    )

    st.stop()


# Required dataset columns

required_columns = [

    "employee_id",
    "first_name",
    "last_name",
    "department",
    "status",
    "annual_gross_eur",
    "pas_rate_pct",
    "transport_monthly_eur",
    "transport_reimbursement_pct",
    "employer_mutuelle_eur",
    "employer_prevoyance_eur",
    "employee_mutuelle_eur",
    "employer_social_rate_assumed_pct"

]

# Read and validate the dataset

try:

    employees = pd.read_csv(
        uploaded_file,
        dtype={"employee_id": str}
    )

    missing_columns = [
        col for col in required_columns
        if col not in employees.columns
    ]

    if missing_columns:
        raise ValueError(
            f"Missing columns: {missing_columns}"
        )

    employees = employees[required_columns].copy()

    if employees.empty:
        raise ValueError("The dataset is empty.")

    if employees.isna().any().any():
        raise ValueError("The dataset contains missing values.")

    if employees["employee_id"].duplicated().any():
        raise ValueError("Duplicate employee IDs found.")

    if not employees["status"].isin(
        ["Cadre", "Non-cadre"]
    ).all():
        raise ValueError("Invalid employee status.")

    numeric_columns = required_columns[5:]

    employees[numeric_columns] = employees[
        numeric_columns
    ].apply(pd.to_numeric, errors="raise")

    if (
        (employees[numeric_columns] < 0)
        | (employees[numeric_columns] == float("inf"))
        | employees[numeric_columns].isna()
    ).any().any():
        raise ValueError("Invalid numerical values.")

    percentage_columns = [
        "pas_rate_pct",
        "transport_reimbursement_pct",
        "employer_social_rate_assumed_pct"
    ]

    if (employees[percentage_columns] > 100).any().any():
        raise ValueError("Percentages cannot exceed 100.")

except Exception as error:

    st.error(f"Invalid employee dataset: {error}")

    st.stop()


# ==================================================
# 7. CALCULATE PAYROLL FOR ALL EMPLOYEES
# ==================================================

calculated_results = employees.apply(
    calculate_payroll,
    axis=1
)

payroll = pd.concat(
    [employees, calculated_results],
    axis=1
)

payroll["full_name"] = (
    payroll["first_name"]
    + " "
    + payroll["last_name"]
)

payroll["employee_label"] = (
    payroll["full_name"]
    + " ("
    + payroll["employee_id"]
    + ")"
)

st.success("Employee database successfully loaded!")


# ==================================================
# 8. CREATE APPLICATION TABS
# ==================================================

tab1, tab2, tab3, tab4 = st.tabs([

    "Company Overview",
    "Individual Payslip",
    "Employee Database",
    "Payroll Analysis"

])


# ==================================================
# 9. COMPANY OVERVIEW
# ==================================================

with tab1:

    st.header("Company Payroll Dashboard")

    total_employees = len(payroll)

    cadre_count = (
        payroll["status"] == "Cadre"
    ).sum()

    non_cadre_count = (
        payroll["status"] == "Non-cadre"
    ).sum()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Employees",
        total_employees
    )

    col2.metric(
        "Cadre Employees",
        cadre_count
    )

    col3.metric(
        "Non-cadre Employees",
        non_cadre_count
    )

    st.divider()

    st.subheader("Monthly Payroll Summary")

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Gross Payroll",
        euro(payroll["monthly_gross"].sum())
    )

    col2.metric(
        "Net Salaries Paid",
        euro(payroll["net_after_tax"].sum())
    )

    col3.metric(
        "Total Company Cost",
        euro(payroll["company_cost"].sum())
    )

    st.divider()

    st.subheader("Tax and Social Contributions")

    col1, col2 = st.columns(2)

    col1.metric(
        "Income Tax Withheld - DGFiP",
        euro(payroll["income_tax"].sum())
    )

    col2.metric(
        "Employee Social Contributions",
        euro(payroll["employee_social"].sum())
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Estimated Employer Contributions",
        euro(payroll["employer_contributions"].sum())
    )

    col4.metric(
        "Total Contributions and Tax",
        euro(
            payroll["total_contributions_and_tax"].sum()
        )
    )

    st.caption(
        "Contributions include payments to social "
        "security, pension and insurance organisations."
    )

    st.divider()

    st.subheader("Projected Annual Payroll")

    col1, col2 = st.columns(2)

    col1.metric(
        "Annual Gross Payroll",
        euro(payroll["annual_gross_eur"].sum())
    )

    col2.metric(
        "Annual Net Salaries",
        euro(payroll["annual_net_salary"].sum())
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Annual Income Tax Withheld",
        euro(payroll["annual_income_tax"].sum())
    )

    col4.metric(
        "Annual Company Cost",
        euro(payroll["annual_company_cost"].sum())
    )


# ==================================================
# 10. INDIVIDUAL EMPLOYEE PAYSLIP
# ==================================================

with tab2:

    st.header("Individual Employee Salary Report")

    selected_employee = st.selectbox(

        "Select Employee Name",

        sorted(payroll["employee_label"].tolist())

    )

    person = payroll[
        payroll["employee_label"] == selected_employee
    ].iloc[0]

    st.divider()

    st.subheader("Employee Information")

    col1, col2 = st.columns(2)

    with col1:

        st.write(
            "Employee Name:",
            person["full_name"]
        )

        st.write(
            "Employee ID:",
            person["employee_id"]
        )

    with col2:

        st.write(
            "Department:",
            person["department"]
        )

        st.write(
            "Employment Status:",
            person["status"]
        )

    st.divider()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Monthly Gross Salary",
        euro(person["monthly_gross"])
    )

    col2.metric(
        "Monthly Net Salary",
        euro(person["net_after_tax"])
    )

    col3.metric(
        "Total Company Cost",
        euro(person["company_cost"])
    )

    # Salary slip summary

    st.subheader("Monthly Salary Breakdown")

    salary_summary = pd.DataFrame({

        "Description": [

            "Annual Gross Salary",
            "Monthly Gross Salary",
            "Employee Social Contributions",
            "Transport Reimbursement",
            "Estimated Net Social Salary",
            "Net Salary Before Income Tax",
            "Net Taxable Income",
            "Income Tax Withheld",
            "Final Net Salary"

        ],

        "Amount": [

            euro(person["annual_gross_eur"]),
            euro(person["monthly_gross"]),
            euro(-person["employee_social"]),
            euro(person["transport_refund"]),
            euro(person["net_social"]),
            euro(person["net_before_tax"]),
            euro(person["net_taxable"]),
            euro(-person["income_tax"]),
            euro(person["net_after_tax"])

        ]

    })

    st.dataframe(
        salary_summary,
        hide_index=True,
        use_container_width=True
    )


    # Detailed salary contributions

    st.subheader("Detailed Employee Contributions")

    contribution_table = pd.DataFrame({

        "Contribution": [

            "Vieillesse plafonnée",
            "Vieillesse déplafonnée",
            "Agirc-Arrco + CEG Tranche 1",
            "Agirc-Arrco + CEG Tranche 2",
            "CET",
            "APEC",
            "CSG deductible",
            "CSG / CRDS non-deductible",
            "Employee Mutuelle",
            "Total Employee Contributions"

        ],

        "Rate": [

            "6.90%",
            "0.40%",
            "4.01%",
            "9.72%",
            "0.14% if applicable",
            "0.024% if Cadre",
            "6.80%",
            "2.90%",
            "Employer-specific",
            "-"

        ],

        "Monthly Amount": [

            euro(person["vieillesse_plafonnee"]),
            euro(person["vieillesse_deplafonnee"]),
            euro(person["retraite_t1"]),
            euro(person["retraite_t2"]),
            euro(person["cet"]),
            euro(person["apec"]),
            euro(person["csg_deductible"]),
            euro(person["csg_non_deductible"]),
            euro(person["employee_mutuelle_eur"]),
            euro(person["employee_social"])

        ]

    })

    st.dataframe(
        contribution_table,
        hide_index=True,
        use_container_width=True
    )


    # Company payments

    st.subheader(
        "Payments Made by the Company for This Employee"
    )

    payment_table = pd.DataFrame({

        "Payment": [

            "Employee Income Tax - DGFiP",
            "Employee Social Contributions",
            "Estimated Employer Contributions",
            "Total Contributions and Income Tax",
            "Transport Reimbursement",
            "Net Salary Transferred to Employee",
            "Total Company Cost"

        ],

        "Monthly Amount": [

            euro(person["income_tax"]),
            euro(person["employee_social"]),
            euro(person["employer_contributions"]),
            euro(person["total_contributions_and_tax"]),
            euro(person["transport_refund"]),
            euro(person["net_after_tax"]),
            euro(person["company_cost"])

        ]

    })

    st.dataframe(
        payment_table,
        hide_index=True,
        use_container_width=True
    )

    st.divider()


    # Employee tax percentages

    st.subheader("Employee Tax and Deduction Percentages")

    col1, col2 = st.columns(2)

    col1.metric(
        "Personal Income Tax Rate (PAS)",
        f"{person['pas_rate_pct']:.2f}%"
    )

    col2.metric(
        "Effective Income Tax / Gross Salary",
        f"{person['effective_income_tax']:.2f}%"
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Employee Social Contributions / Gross",
        f"{person['employee_social_percentage']:.2f}%"
    )

    col4.metric(
        "Total Employee Deductions / Gross",
        f"{person['total_employee_deduction_percentage']:.2f}%"
    )


    # Additional information

    with st.expander("Additional Payroll Information"):

        st.write(
            "2026 Monthly Social Security Ceiling:",
            euro(PMSS)
        )

        st.write(
            "Salary Tranche 1:",
            euro(person["tranche_1"])
        )

        st.write(
            "Salary Tranche 2:",
            euro(person["tranche_2"])
        )

        st.write(
            "CSG Calculation Base:",
            euro(person["csg_base"])
        )

        st.write(
            "Employer Mutuelle:",
            euro(person["employer_mutuelle_eur"])
        )

        st.write(
            "Employer Prévoyance:",
            euro(person["employer_prevoyance_eur"])
        )

        st.write(
            "Monthly Transport Subscription:",
            euro(person["transport_monthly_eur"])
        )

        st.write(
            "Transport Reimbursement Rate:",
            f"{person['transport_reimbursement_pct']}%"
        )

        st.write(
            "Assumed Employer Contribution Rate:",
            f"{person['employer_social_rate_assumed_pct']}%"
        )


    # Annual summary

    st.subheader("Projected Annual Salary Summary")

    col1, col2 = st.columns(2)

    col1.metric(
        "Annual Gross Salary",
        euro(person["annual_gross_eur"])
    )

    col2.metric(
        "Annual Net Salary",
        euro(person["annual_net_salary"])
    )

    col3, col4 = st.columns(2)

    col3.metric(
        "Annual Income Tax",
        euro(person["annual_income_tax"])
    )

    col4.metric(
        "Annual Company Cost",
        euro(person["annual_company_cost"])
    )


    # Download individual salary report

    individual_report = payroll[
        payroll["employee_id"] == person["employee_id"]
    ]

    st.download_button(

        label="Download Employee Salary Report",

        data=individual_report.to_csv(
            index=False
        ).encode("utf-8-sig"),

        file_name=(
            f"Salary_Report_{person['employee_id']}.csv"
        ),

        mime="text/csv"

    )


# ==================================================
# 11. EMPLOYEE DATABASE
# ==================================================

with tab3:

    st.header("Company Employee Database")

    department_filter = st.selectbox(

        "Filter by Department",

        ["All"] + sorted(
            payroll["department"].unique().tolist()
        )

    )

    status_filter = st.selectbox(

        "Filter by Employment Status",

        ["All", "Cadre", "Non-cadre"]

    )

    filtered = payroll.copy()

    if department_filter != "All":

        filtered = filtered[
            filtered["department"] == department_filter
        ]

    if status_filter != "All":

        filtered = filtered[
            filtered["status"] == status_filter
        ]

    display_columns = {

        "employee_id": "Employee ID",
        "full_name": "Employee Name",
        "department": "Department",
        "status": "Status",
        "annual_gross_eur": "Annual Gross",
        "monthly_gross": "Monthly Gross",
        "employee_social": "Employee Contributions",
        "pas_rate_pct": "PAS Rate (%)",
        "income_tax": "Income Tax",
        "net_after_tax": "Net Salary",
        "employer_contributions": "Employer Contributions",
        "company_cost": "Company Cost"

    }

    display = filtered[
        list(display_columns)
    ].rename(columns=display_columns)

    money_columns = [

        "Annual Gross",
        "Monthly Gross",
        "Employee Contributions",
        "Income Tax",
        "Net Salary",
        "Employer Contributions",
        "Company Cost"

    ]

    st.dataframe(

        display.style.format({

            **{
                col: euro
                for col in money_columns
            },

            "PAS Rate (%)": "{:.2f}%"

        }),

        hide_index=True,
        use_container_width=True

    )

    st.write(
        "Number of employees displayed:",
        len(filtered)
    )

    st.download_button(

        label="Download Complete Company Payroll",

        data=payroll.to_csv(
            index=False
        ).encode("utf-8-sig"),

        file_name="Company_Payroll_Report.csv",

        mime="text/csv"

    )


# ==================================================
# 12. PAYROLL ANALYSIS AND CHARTS
# ==================================================

with tab4:

    st.header("Company Payroll Analysis")

    st.subheader("Monthly Payroll by Department")

    department_summary = payroll.groupby(

        "department"

    )[[

        "monthly_gross",
        "net_after_tax",
        "income_tax",
        "employee_social",
        "employer_contributions",
        "company_cost"

    ]].sum()

    department_summary.columns = [

        "Gross Salary",
        "Net Salary",
        "Income Tax",
        "Employee Contributions",
        "Employer Contributions",
        "Company Cost"

    ]

    st.dataframe(
        department_summary.style.format(euro),
        use_container_width=True
    )

    st.bar_chart(

        department_summary[[

            "Gross Salary",
            "Net Salary",
            "Company Cost"

        ]]

    )

    st.subheader("Cadre vs Non-cadre Payroll")

    status_summary = payroll.groupby(

        "status"

    )[[

        "monthly_gross",
        "net_after_tax",
        "income_tax",
        "employee_social",
        "employer_contributions",
        "company_cost"

    ]].sum()

    status_summary.columns = [

        "Gross Salary",
        "Net Salary",
        "Income Tax",
        "Employee Contributions",
        "Employer Contributions",
        "Company Cost"

    ]

    st.dataframe(
        status_summary.style.format(euro),
        use_container_width=True
    )

    st.bar_chart(

        status_summary[[

            "Gross Salary",
            "Net Salary",
            "Company Cost"

        ]]

    )

    st.subheader("Company Expenditure Distribution")

    expenditure = pd.DataFrame({

        "Category": [

            "Net Salaries",
            "Employee Contributions",
            "Employer Contributions",
            "Income Tax"

        ],

        "Amount": [

            payroll["net_after_tax"].sum(),
            payroll["employee_social"].sum(),
            payroll["employer_contributions"].sum(),
            payroll["income_tax"].sum()

        ]

    })

    st.bar_chart(
        expenditure.set_index("Category")
    )

    st.subheader("Income Tax vs Gross Salary")

    st.scatter_chart(

        payroll,

        x="monthly_gross",

        y="income_tax",

        color="status"

    )


# ==================================================
# 13. IMPORTANT INFORMATION
# ==================================================

st.divider()

st.warning(

    "This application is a payroll estimation and "
    "learning tool, not a certified French payroll system. "
    "It uses simplified 2026 contribution rules and "
    "illustrative employer contribution rates. "
    "Annual estimates assume 12 identical months. "
    "Leave, overtime, special exemptions, payroll "
    "regularisations and other individual adjustments "
    "are not included. Use fictional employee data only."

)
