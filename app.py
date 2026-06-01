import streamlit as st
import pandas as pd
import os
from datetime import datetime

# Page config
st.set_page_config(page_title="Lab Inventory", layout="wide", initial_sidebar_state="expanded")

# Title
st.title("🧪 Lab Inventory Management System")
st.markdown("Data management of lab - Chemicals, Samples, Books, Drawers")

# File path for database
DATA_FILE = "lab_inventory.csv"

# Initialize session state
if 'data' not in st.session_state:
    if os.path.exists(DATA_FILE):
        st.session_state.data = pd.read_csv(DATA_FILE)
    else:
        st.session_state.data = pd.DataFrame(columns=['Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf', 'Date Added', 'Notes'])

def save_data():
    st.session_state.data.to_csv(DATA_FILE, index=False)

def add_item(name, category, quantity, location, drawer, notes):
    new_item = {
        'Item Name': name,
        'Category': category,
        'Quantity': quantity,
        'Location': location,
        'Drawer/Shelf': drawer,
        'Date Added': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'Notes': notes
    }
    st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_item])], ignore_index=True)
    save_data()

def delete_item(index):
    st.session_state.data = st.session_state.data.drop(index).reset_index(drop=True)
    save_data()

def update_item(index, name, category, quantity, location, drawer, notes):
    st.session_state.data.at[index, 'Item Name'] = name
    st.session_state.data.at[index, 'Category'] = category
    st.session_state.data.at[index, 'Quantity'] = quantity
    st.session_state.data.at[index, 'Location'] = location
    st.session_state.data.at[index, 'Drawer/Shelf'] = drawer
    st.session_state.data.at[index, 'Notes'] = notes
    save_data()

# Sidebar navigation
with st.sidebar:
    st.header("Navigation")
    page = st.radio("Select Page:", ["🏠 Dashboard", "➕ Add Item", "🔍 Search", "📋 View All", "📥 Export"])

if page == "🏠 Dashboard":
    st.header("📊 Dashboard")
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("Total Items", len(st.session_state.data))
    with col2:
        categories = st.session_state.data['Category'].nunique() if len(st.session_state.data) > 0 else 0
        st.metric("Categories", categories)
    with col3:
        locations = st.session_state.data['Location'].nunique() if len(st.session_state.data) > 0 else 0
        st.metric("Locations", locations)
    with col4:
        total_qty = st.session_state.data['Quantity'].sum() if len(st.session_state.data) > 0 else 0
        st.metric("Total Quantity", total_qty)
    
    if len(st.session_state.data) > 0:
        st.subheader("Items by Category")
        category_counts = st.session_state.data['Category'].value_counts()
        st.bar_chart(category_counts)
    else:
        st.info("No items added yet. Go to 'Add Item' to start!")

elif page == "➕ Add Item":
    st.header("➕ Add New Item")
    with st.form("add_item_form"):
        col1, col2 = st.columns(2)
        with col1:
            name = st.text_input("Item Name*", placeholder="e.g., Sodium Chloride")
            category = st.selectbox("Category*", ["Chemical", "Sample", "Book", "Equipment", "Other"])
            quantity = st.number_input("Quantity*", min_value=0, value=1)
        with col2:
            location = st.text_input("Location*", placeholder="e.g., Lab A, Room 101")
            drawer = st.text_input("Drawer/Shelf*", placeholder="e.g., Drawer 3, Shelf 2")
            notes = st.text_area("Notes", placeholder="Any additional information")
        
        submitted = st.form_submit_button("✅ Add Item")
        if submitted:
            if name and category and location and drawer:
                add_item(name, category, quantity, location, drawer, notes)
                st.success(f"✅ '{name}' added successfully!")
                st.rerun()
            else:
                st.error("Please fill in all required fields (marked with *)")

elif page == "🔍 Search":
    st.header("🔍 Search Items")
    search_query = st.text_input("Search by name, location, or drawer", placeholder="Type to search...")
    
    if search_query:
        mask = st.session_state.data.astype(str).apply(lambda x: x.str.contains(search_query, case=False, na=False)).any(axis=1)
        results = st.session_state.data[mask]
        
        if len(results) > 0:
            st.success(f"Found {len(results)} matching item(s)")
            st.dataframe(results, use_container_width=True)
        else:
            st.warning("No items found matching your search.")
    else:
        st.info("Enter a search term to find items")

elif page == "📋 View All":
    st.header("📋 View All Items")
    
    if len(st.session_state.data) > 0:
        # Filter options
        col1, col2 = st.columns(2)
        with col1:
            filter_category = st.multiselect("Filter by Category", st.session_state.data['Category'].unique())
        with col2:
            filter_location = st.multiselect("Filter by Location", st.session_state.data['Location'].unique())
        
        # Apply filters
        filtered_data = st.session_state.data.copy()
        if filter_category:
            filtered_data = filtered_data[filtered_data['Category'].isin(filter_category)]
        if filter_location:
            filtered_data = filtered_data[filtered_data['Location'].isin(filter_location)]
        
        st.dataframe(filtered_data, use_container_width=True)
        
        # Edit/Delete section
        st.subheader("Edit or Delete Items")
        item_to_edit = st.selectbox("Select item to edit/delete", 
                                     [f"{i}: {row['Item Name']}" for i, row in st.session_state.data.iterrows()])
        
        if item_to_edit:
            index = int(item_to_edit.split(":")[0])
            item = st.session_state.data.iloc[index]
            
            with st.form("edit_form"):
                col1, col2 = st.columns(2)
                with col1:
                    new_name = st.text_input("Item Name", value=item['Item Name'])
                    new_category = st.selectbox("Category", ["Chemical", "Sample", "Book", "Equipment", "Other"], 
                                               index=["Chemical", "Sample", "Book", "Equipment", "Other"].index(item['Category']))
                    new_quantity = st.number_input("Quantity", min_value=0, value=int(item['Quantity']))
                with col2:
                    new_location = st.text_input("Location", value=item['Location'])
                    new_drawer = st.text_input("Drawer/Shelf", value=item['Drawer/Shelf'])
                    new_notes = st.text_area("Notes", value=item['Notes'])
                
                col1, col2 = st.columns(2)
                with col1:
                    if st.form_submit_button("💾 Update Item"):
                        update_item(index, new_name, new_category, new_quantity, new_location, new_drawer, new_notes)
                        st.success("Item updated!")
                        st.rerun()
                with col2:
                    if st.form_submit_button("🗑️ Delete Item", help="Delete this item"):
                        delete_item(index)
                        st.success("Item deleted!")
                        st.rerun()
    else:
        st.info("No items in inventory. Go to 'Add Item' to start!")

elif page == "📥 Export":
    st.header("📥 Export Data")
    
    if len(st.session_state.data) > 0:
        csv = st.session_state.data.to_csv(index=False)
        st.download_button(
            label="📥 Download as CSV",
            data=csv,
            file_name=f"lab_inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv"
        )
        
        st.subheader("Preview")
        st.dataframe(st.session_state.data, use_container_width=True)
    else:
        st.info("No data to export yet.")
