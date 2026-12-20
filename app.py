
import streamlit as st
from datetime import date
import csv
import io

st.set_page_config(
    page_title="Smart Expense Tracker",
    page_icon="💰",
    layout="wide"
)

# Session storage
if "transactions" not in st.session_state:
    st.session_state.transactions = []

if "budget" not in st.session_state:
    st.session_state.budget = 20000



st.markdown("""
<style>

/* Overall background */
.stApp {
    background-color: #f3f7f5;
    color: #000000;
}

/* All normal text */
h1, h2, h3, h4, p, label {
    color: #000000 !important;
}

/* All buttons */
.stButton button,
.stFormSubmitButton button,
.stDownloadButton button {
    background-color: #000000 !important;
    color: #ffffff !important;
    border: 1px solid #000000 !important;
    border-radius: 9px !important;
    font-weight: 600 !important;
}

/* Button text */
.stButton button p,
.stButton button span,
.stFormSubmitButton button p,
.stDownloadButton button p {
    color: #ffffff !important;
}

/* Button hover */
.stButton button:hover,
.stFormSubmitButton button:hover,
.stDownloadButton button:hover {
    background-color: #333333 !important;
    color: #ffffff !important;
}

/* Input fields */
.stTextInput input,
.stNumberInput input {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Cards */
div[data-testid="stMetric"] {
    background-color: #ffffff !important;
    border: 1px solid #dddddd;
    border-radius: 12px;
    padding: 18px;
}

div[data-testid="stMetric"] label,
div[data-testid="stMetric"] [data-testid="stMetricValue"] {
    color: #000000 !important;
}

/* Expanders */
div[data-testid="stExpander"] {
    background-color: #ffffff !important;
    color: #000000 !important;
}

/* Select boxes */
div[data-baseweb="select"] {
    background-color: #ffffff !important;
    color: #000000 !important;
}

</style>
""", unsafe_allow_html=True)



# Header
st.title("💰 Smart Expense Tracker")
st.caption("Manage your money. Track your spending. Save smarter.")

st.divider()

# Add transaction
st.subheader("➕ Add New Transaction")

with st.form("transaction_form"):
    col1, col2 = st.columns(2)

    with col1:
        transaction_type = st.selectbox(
            "Transaction Type",
            ["Expense", "Income"]
        )

        amount = st.number_input(
            "Amount (PKR)",
            min_value=1,
            value=500,
            step=100
        )

        category = st.selectbox(
            "Category",
            [
                "Food",
                "Transport",
                "Education",
                "Shopping",
                "Bills",
                "Health",
                "Entertainment",
                "Salary",
                "Other"
            ]
        )

    with col2:
        description = st.text_input(
            "Description",
            placeholder="e.g. University lunch"
        )

        transaction_date = st.date_input(
            "Date",
            value=date.today()
        )

    submitted = st.form_submit_button(
        "Add Transaction",
        use_container_width=True
    )

    if submitted:
        st.session_state.transactions.append({
            "Type": transaction_type,
            "Amount": amount,
            "Category": category,
            "Description": description,
            "Date": str(transaction_date)
        })
        st.success("Transaction added successfully!")
        st.rerun()

st.divider()

# Calculate totals
transactions = st.session_state.transactions

income = sum(
    x["Amount"] for x in transactions
    if x["Type"] == "Income"
)

expenses = sum(
    x["Amount"] for x in transactions
    if x["Type"] == "Expense"
)

balance = income - expenses

# Summary
st.subheader("📊 Financial Overview")

c1, c2, c3 = st.columns(3)

c1.metric("Total Income", f"PKR {income:,.0f}")
c2.metric("Total Expenses", f"PKR {expenses:,.0f}")
c3.metric("Remaining Balance", f"PKR {balance:,.0f}")

st.divider()

# Budget
st.subheader("🎯 Monthly Budget")

st.session_state.budget = st.number_input(
    "Set your monthly expense budget (PKR)",
    min_value=1000,
    value=st.session_state.budget,
    step=1000
)

monthly_expenses = sum(
    x["Amount"] for x in transactions
    if x["Type"] == "Expense"
    and x["Date"][:7] == date.today().strftime("%Y-%m")
)

st.write(
    f"Monthly spending: PKR {monthly_expenses:,.0f}"
)

progress = min(
    monthly_expenses / st.session_state.budget,
    1.0
)

st.progress(progress)

if monthly_expenses > st.session_state.budget:
    st.error("⚠️ You have exceeded your monthly budget!")
else:
    st.success(
        f"Budget remaining: PKR "
        f"{st.session_state.budget - monthly_expenses:,.0f}"
    )

st.divider()

# Expense categories
st.subheader("📈 Expense Categories")

category_totals = {}

for item in transactions:
    if item["Type"] == "Expense":
        category_totals[item["Category"]] = (
            category_totals.get(item["Category"], 0)
            + item["Amount"]
        )

if category_totals:
    st.bar_chart(category_totals)
else:
    st.info("Add expenses to see your spending chart.")

st.divider()

# Transaction history
st.subheader("📋 Transaction History")

if transactions:
    for i, item in enumerate(reversed(transactions)):
        with st.expander(
            f"{item['Type']} | PKR {item['Amount']:,} | {item['Category']}"
        ):
            st.write("Description:", item["Description"])
            st.write("Date:", item["Date"])

            if st.button("Delete Transaction", key=f"delete_{i}"):
                actual_index = len(transactions) - 1 - i
                st.session_state.transactions.pop(actual_index)
                st.rerun()

    # CSV download
    output = io.StringIO()
    writer = csv.DictWriter(
        output,
        fieldnames=[
            "Type", "Amount", "Category",
            "Description", "Date"
        ]
    )
    writer.writeheader()
    writer.writerows(transactions)

    st.download_button(
        "📥 Download Transactions CSV",
        output.getvalue(),
        file_name="my_expenses.csv",
        mime="text/csv"
    )
else:
    st.info("No transactions added yet.")

st.divider()

# Saving tips
st.subheader("💡 Smart Saving Tips")

if expenses == 0:
    st.write("Start adding your expenses to receive useful saving insights.")
else:
    highest = max(
        category_totals,
        key=category_totals.get
    ) if category_totals else None

    if highest:
        st.write(
            f"Your highest spending category is **{highest}**."
        )
        st.write(
            "Try setting a spending limit for this category "
            "to improve your savings."
        )

st.caption("Smart Expense Tracker | Student Project")
