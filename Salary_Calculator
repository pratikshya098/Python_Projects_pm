# 1. IMPORT LIBRARY
import streamlit as st

# 2. APPLICATION TITLE
st.title("Salary Calculator")
st.write("Calculate your monthly and annual salary")

# 3. INPUT
monthly_salary = st.number_input(
    "Monthly gross salary (EUR)",
    min_value=0.0,
    value=4000.0
)

tax_percentage = st.number_input(
    "Tax percentage (%)",
    min_value=0.0,
    max_value=100.0,
    value=20.0
)

# 4. PROCESSING
monthly_tax = monthly_salary * tax_percentage / 100
monthly_net_salary = monthly_salary - monthly_tax
annual_gross_salary = monthly_salary * 12
annual_net_salary = monthly_net_salary * 12

# 5. OUTPUT
st.subheader("Salary breakdown")

st.write("Monthly tax =", round(monthly_tax, 2), "EUR")
st.write("Monthly net salary =", round(monthly_net_salary, 2), "EUR")
st.write("Annual gross salary =", round(annual_gross_salary, 2), "EUR")
st.write("Annual net salary =", round(annual_net_salary, 2), "EUR")

st.caption("Assumes a flat tax rate and 12 monthly payments.")
