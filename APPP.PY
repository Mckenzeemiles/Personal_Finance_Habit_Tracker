import streamlit as st
import pandas as pd
from datetime import date
import os


DATA_FILE = "finance_data.csv"


if 'logged_in' not in st.session_state:
    st.session_state['logged_in'] = False

if not st.session_state['logged_in']:
    st.title("🔐 Finance Tracker Login")
    
    password = st.text_input("Enter Access PIN", type="password")
    if st.button("Login"):
        if password == "1234": 
            st.session_state['logged_in'] = True
            st.rerun()
        else:
            st.error("Incorrect Password")
    st.stop() 


def load_data():
    try:
        return pd.read_csv(DATA_FILE)
    except FileNotFoundError:
        
        return pd.DataFrame(columns=["Date", "Category", "Type", "Amount"])

data = load_data()


page = st.sidebar.selectbox("Select Page", ["Tracker", "Analysis"])

if page == "Tracker":
    st.sidebar.header("Add New Transaction")
    
   
    with st.sidebar.form("entry_form", clear_on_submit=True):
        amount = st.number_input("Amount (₦)", min_value=0.0, step=100.0)
        t_type = st.selectbox("Type", ["Expense", "Income"])
        category = st.selectbox("Category", ["Food", "Rent", "Salary", "Transport", "Entertainment", "Other"])
        t_date = st.date_input("Date", date.today())
        
        submitted = st.form_submit_button("Save Transaction")
        
        if submitted:
            new_entry = pd.DataFrame([[t_date, category, t_type, amount]], 
                                     columns=["Date", "Category", "Type", "Amount"])
            data = pd.concat([data, new_entry], ignore_index=True)
            data.to_csv(DATA_FILE, index=False)
            st.sidebar.success("Saved!")
            st.rerun()

    
    st.sidebar.markdown("---")
    if st.sidebar.button("🗑️ Clear All Records"):
        empty_df = pd.DataFrame(columns=["Date", "Category", "Type", "Amount"])
        empty_df.to_csv(DATA_FILE, index=False)
        st.sidebar.warning("Data deleted. Reloading...")
        st.rerun()


if not data.empty:
    
    total_income = data[data["Type"] == "Income"]["Amount"].sum()
    total_expense = data[data["Type"] == "Expense"]["Amount"].sum()
    balance = total_income - total_expense

    if page == "Tracker":
        st.title("💰 Financial Overview")
        
        
        col1, col2, col3 = st.columns(3)
        col1.metric("Total Income", f"₦{total_income:,.1f}")
        col2.metric("Total Expense", f"₦{total_expense:,.1f}")
        col3.metric("Current Balance", f"₦{balance:,.1f}")

        st.markdown("---")
        st.subheader("Spending by Category")
        expense_data = data[data["Type"] == "Expense"]
        if not expense_data.empty:
           
            st.bar_chart(expense_data.groupby("Category")["Amount"].sum())
        
        st.subheader("Recent Transactions")
        st.dataframe(data.sort_values(by="Date", ascending=False))

    elif page == "Analysis":
        st.title("📊 Deep Dive Analysis")
        
        
        st.subheader("🎯 Monthly Budget Goal (₦20,000)")
        budget_limit = 20000
        progress = min(total_expense / budget_limit, 1.0)
        st.progress(progress)
        
        if total_expense > budget_limit:
            st.error(f"⚠️ You are over budget by ₦{total_expense - budget_limit:,.1f}")
        else:
            st.success(f"✅ You have ₦{budget_limit - total_expense:,.1f} remaining.")
            
        st.markdown("---")
        st.subheader("🔝 Top Expense Categories")
        top_cats = data[data["Type"] == "Expense"].groupby("Category")["Amount"].sum().round(1).sort_values(ascending=False)
        st.table(top_cats)

       
        st.markdown("---")
        st.subheader("📋 Data Summary")
        
        
        st.write("Preview of records to be exported:")
        st.dataframe(data.tail(5)) 

        st.subheader("📤 Export Records")
       
        csv_data = data.to_csv(index=False).encode('utf-8')
        
       
        st.download_button(
            label="Download Data as CSV",
            data=csv_data,
            file_name=f'finance_report_{date.today()}.csv',
            mime='text/csv',
            key='download-csv'
        )

else:
    st.title("👋 Welcome!")
    st.info("Start by adding a transaction in the sidebar to see your dashboard.")

