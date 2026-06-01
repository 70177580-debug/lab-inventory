import streamlit as st
import pandas as pd
import os
from datetime import datetime
import uuid
from PIL import Image
import io

# Page config
st.set_page_config(
    page_title="🧪 Lab Inventory Pro",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://streamlit.io',
        'Report a bug': "https://github.com",
        'About': "Lab Inventory Management System v2.0"
    }
)

# Custom CSS for lab theme
st.markdown("""
    <style>
    /* Lab theme colors */
    :root {
        --primary-color: #1f77b4;
        --secondary-color: #ff7f0e;
        --success-color: #2ca02c;
        --danger-color: #d62728;
    }
    
    .main {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    }
    
    .stTabs [data-baseweb="tab-list"] button {
        background-color: #f0f2f6;
        border-radius: 10px;
        margin: 5px;
        border: 2px solid #667eea;
    }
    
    .stTabs [data-baseweb="tab-list"] button[aria-selected="true"] {
        background-color: #667eea;
        color: white;
    }
    
    .success-box {
        background-color: #d4edda;
        border-left: 5px solid #28a745;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    .info-box {
        background-color: #d1ecf1;
        border-left: 5px solid #17a2b8;
        padding: 15px;
        border-radius: 5px;
        margin: 10px 0;
    }
    
    .card {
        background-color: white;
        border-radius: 10px;
        padding: 20px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        margin: 10px 0;
    }
    
    h1 {
        color: white;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        text-align: center;
    }
    
    h2 {
        color: #667eea;
        border-bottom: 3px solid #667eea;
        padding-bottom: 10px;
    }
    </style>
""", unsafe_allow_html=True)

# File paths
DATA_FILE = "lab_inventory.csv"
IMAGES_DIR = "item_images"

# Create images directory if it doesn't exist
if not os.path.exists(IMAGES_DIR):
    os.makedirs(IMAGES_DIR)

# Initialize session state
if 'data' not in st.session_state:
    if os.path.exists(DATA_FILE):
        st.session_state.data = pd.read_csv(DATA_FILE)
    else:
        st.session_state.data = pd.DataFrame(columns=[
            'ID', 'Item Name', 'Category', 'Quantity', 'Location', 
            'Drawer/Shelf', 'Date Added', 'Notes', 'Image Path'
        ])

if 'show_success' not in st.session_state:
    st.session_state.show_success = False

def save_data():
    st.session_state.data.to_csv(DATA_FILE, index=False)

def generate_item_id():
    return f"LAB-{uuid.uuid4().hex[:8].upper()}"

def add_item(name, category, quantity, location, drawer, notes, image=None):
    item_id = generate_item_id()
    image_path = None
    
    # Save image if provided
    if image is not None:
        image_filename = f"{item_id}_{name.replace(' ', '_')}.png"
        image_path = os.path.join(IMAGES_DIR, image_filename)
        with open(image_path, "wb") as f:
            f.write(image.getbuffer())
    
    new_item = {
        'ID': item_id,
        'Item Name': name,
        'Category': category,
        'Quantity': quantity,
        'Location': location,
        'Drawer/Shelf': drawer,
        'Date Added': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'Notes': notes,
        'Image Path': image_path if image_path else ''
    }
    st.session_state.data = pd.concat([st.session_state.data, pd.DataFrame([new_item])], ignore_index=True)
    save_data()
    st.session_state.show_success = True

def delete_item(index):
    # Delete associated image if exists
    image_path = st.session_state.data.iloc[index]['Image Path']
    if image_path and os.path.exists(image_path):
        os.remove(image_path)
    
    st.session_state.data = st.session_state.data.drop(index).reset_index(drop=True)
    save_data()

def update_item(index, name, category, quantity, location, drawer, notes, image=None):
    # Update image if new one provided
    if image is not None:
        old_image_path = st.session_state.data.iloc[index]['Image Path']
        if old_image_path and os.path.exists(old_image_path):
            os.remove(old_image_path)
        
        item_id = st.session_state.data.iloc[index]['ID']
        image_filename = f"{item_id}_{name.replace(' ', '_')}.png"
        image_path = os.path.join(IMAGES_DIR, image_filename)
        with open(image_path, "wb") as f:
            f.write(image.getbuffer())
        st.session_state.data.at[index, 'Image Path'] = image_path
    
    st.session_state.data.at[index, 'Item Name'] = name
    st.session_state.data.at[index, 'Category'] = category
    st.session_state.data.at[index, 'Quantity'] = quantity
    st.session_state.data.at[index, 'Location'] = location
    st.session_state.data.at[index, 'Drawer/Shelf'] = drawer
    st.session_state.data.at[index, 'Notes'] = notes
    save_data()

def get_suggestions(query):
    """Get item name suggestions based on query"""
    if len(query) < 1:
        return []
    suggestions = st.session_state.data[
        st.session_state.data['Item Name'].str.contains(query, case=False, na=False)
    ]['Item Name'].unique().tolist()
    return suggestions[:5]  # Return top 5 suggestions

# Header
st.markdown("""
    <h1>🧪 LAB INVENTORY PRO</h1>
    <p style='text-align: center; color: white; font-size: 18px;'>
    Advanced Laboratory Data Management System
    </p>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown("### 🔬 Navigation")
    page = st.radio(
        "Select Page:",
        [
            "📊 Dashboard",
            "➕ Add Item",
            "🔍 Search",
            "📋 View All",
            "📤 Bulk Import",
            "📥 Export"
        ],
        key="nav_radio"
    )
    
    st.markdown("---")
    st.markdown("### 📈 Quick Stats")
    total_items = len(st.session_state.data)
    st.metric("Total Items", total_items)
    
    if len(st.session_state.data) > 0:
        st.metric("Total Quantity", int(st.session_state.data['Quantity'].sum()))

# Dashboard
if page == "📊 Dashboard":
    st.markdown("<h2>📊 Dashboard</h2>", unsafe_allow_html=True)
    
    if len(st.session_state.data) > 0:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🧬 Total Items",
                len(st.session_state.data),
                delta="items"
            )
        
        with col2:
            categories = st.session_state.data['Category'].nunique()
            st.metric(
                "📂 Categories",
                categories,
                delta="types"
            )
        
        with col3:
            locations = st.session_state.data['Location'].nunique()
            st.metric(
                "📍 Locations",
                locations,
                delta="places"
            )
        
        with col4:
            total_qty = st.session_state.data['Quantity'].sum()
            st.metric(
                "📦 Total Quantity",
                int(total_qty),
                delta="units"
            )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Items by Category")
            category_counts = st.session_state.data['Category'].value_counts()
            st.bar_chart(category_counts)
        
        with col2:
            st.subheader("📍 Items by Location")
            location_counts = st.session_state.data['Location'].value_counts()
            st.bar_chart(location_counts)
        
        st.markdown("---")
        st.subheader("🆕 Recently Added Items")
        recent_items = st.session_state.data.tail(5)[['ID', 'Item Name', 'Category', 'Quantity', 'Date Added']]
        st.dataframe(recent_items, use_container_width=True)
    else:
        st.info("🚀 No items added yet. Go to 'Add Item' to start your inventory!")

# Add Item
elif page == "➕ Add Item":
    st.markdown("<h2>➕ Add New Item to Inventory</h2>", unsafe_allow_html=True)
    
    with st.form("add_item_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        
        with col1:
            name = st.text_input("📝 Item Name*", placeholder="e.g., Sodium Chloride")
            category = st.selectbox(
                "📂 Category*",
                ["Chemical", "Sample", "Book", "Equipment", "Reagent", "Tool", "Other"]
            )
            quantity = st.number_input("📦 Quantity*", min_value=0, value=1, step=1)
        
        with col2:
            location = st.text_input("📍 Location*", placeholder="e.g., Lab A, Room 101")
            drawer = st.text_input("🗄️ Drawer/Shelf*", placeholder="e.g., Drawer 3, Shelf 2")
            notes = st.text_area("📝 Notes", placeholder="Any additional information...")
        
        st.markdown("---")
        st.subheader("📸 Upload Item Image (Optional)")
        uploaded_image = st.file_uploader(
            "Choose an image file",
            type=["jpg", "jpeg", "png", "gif"],
            key="item_image"
        )
        
        if uploaded_image is not None:
            image = Image.open(uploaded_image)
            st.image(image, width=200, caption="Preview")
        
        st.markdown("---")
        col1, col2 = st.columns(2)
        
        with col1:
            submitted = st.form_submit_button("✅ Add Item", use_container_width=True)
        
        with col2:
            st.form_submit_button("❌ Clear Form", use_container_width=True)
        
        if submitted:
            if name and category and location and drawer:
                add_item(name, category, quantity, location, drawer, notes, uploaded_image)
                st.balloons()
                st.markdown("""
                    <div style='background-color: #d4edda; border-left: 5px solid #28a745; padding: 15px; border-radius: 5px; margin: 10px 0;'>
                    <h3 style='color: #155724; margin-top: 0;'>✅ Success!</h3>
                    <p style='color: #155724; margin-bottom: 0;'>Item '<b>{}</b>' has been added to your inventory!</p>
                    </div>
                """.format(name), unsafe_allow_html=True)
            else:
                st.error("❌ Please fill in all required fields (marked with *)")

# Search
elif page == "🔍 Search":
    st.markdown("<h2>🔍 Search Items</h2>", unsafe_allow_html=True)
    
    search_query = st.text_input(
        "🔎 Search by name, location, ID, or drawer",
        placeholder="Type to search... (auto-suggestions enabled)"
    )
    
    # Auto-suggestions
    if search_query:
        suggestions = get_suggestions(search_query)
        if suggestions:
            st.write("💡 **Suggestions:**")
            for sugg in suggestions:
                if st.button(sugg, key=f"sugg_{sugg}"):
                    search_query = sugg
        
        # Search results
        mask = (
            st.session_state.data['Item Name'].str.contains(search_query, case=False, na=False) |
            st.session_state.data['Location'].str.contains(search_query, case=False, na=False) |
            st.session_state.data['ID'].str.contains(search_query, case=False, na=False) |
            st.session_state.data['Drawer/Shelf'].str.contains(search_query, case=False, na=False)
        )
        results = st.session_state.data[mask]
        
        if len(results) > 0:
            st.success(f"✅ Found {len(results)} matching item(s)")
            
            for idx, row in results.iterrows():
                with st.container():
                    col1, col2 = st.columns([3, 1])
                    
                    with col1:
                        st.markdown(f"""
                            <div style='background-color: #f0f2f6; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea;'>
                            <h4 style='margin-top: 0;'>🆔 {row['ID']}</h4>
                            <p><b>Name:</b> {row['Item Name']}</p>
                            <p><b>Category:</b> {row['Category']} | <b>Quantity:</b> {row['Quantity']}</p>
                            <p><b>Location:</b> {row['Location']} | <b>Drawer:</b> {row['Drawer/Shelf']}</p>
                            <p><b>Added:</b> {row['Date Added']}</p>
                            <p><b>Notes:</b> {row['Notes']}</p>
                            </div>
                        """, unsafe_allow_html=True)
                    
                    with col2:
                        if row['Image Path'] and os.path.exists(row['Image Path']):
                            image = Image.open(row['Image Path'])
                            st.image(image, width=150, caption="Item Image")
        else:
            st.warning("❌ No items found matching your search.")
    else:
        st.info("💡 Enter a search term to find items in your inventory")

# View All
elif page == "📋 View All":
    st.markdown("<h2>📋 View & Manage Inventory</h2>", unsafe_allow_html=True)
    
    if len(st.session_state.data) > 0:
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_category = st.multiselect(
                "📂 Filter by Category",
                st.session_state.data['Category'].unique()
            )
        
        with col2:
            filter_location = st.multiselect(
                "📍 Filter by Location",
                st.session_state.data['Location'].unique()
            )
        
        with col3:
            sort_by = st.selectbox(
                "📊 Sort by",
                ["Item Name", "Quantity", "Date Added", "Category"]
            )
        
        # Apply filters
        filtered_data = st.session_state.data.copy()
        if filter_category:
            filtered_data = filtered_data[filtered_data['Category'].isin(filter_category)]
        if filter_location:
            filtered_data = filtered_data[filtered_data['Location'].isin(filter_location)]
        
        # Sort
        filtered_data = filtered_data.sort_values(by=sort_by)
        
        st.markdown(f"**📊 Showing {len(filtered_data)} item(s)**")
        st.dataframe(filtered_data[['ID', 'Item Name', 'Category', 'Quantity', 'Location', 'Date Added']], 
                    use_container_width=True)
        
        st.markdown("---")
        st.subheader("✏️ Edit or Delete Items")
        
        item_options = [f"🆔 {row['ID']} - {row['Item Name']}" 
                       for idx, row in st.session_state.data.iterrows()]
        selected_item = st.selectbox("Select item to manage:", item_options)
        
        if selected_item:
            item_id = selected_item.split(" - ")[0].replace("🆔 ", "")
            # Find actual index
            index = st.session_state.data[st.session_state.data['ID'] == item_id].index[0]
            item = st.session_state.data.iloc[index]
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                    <div style='background-color: #e3f2fd; padding: 15px; border-radius: 8px;'>
                    <h4>📋 Current Details</h4>
                    <p><b>ID:</b> {item['ID']}</p>
                    <p><b>Name:</b> {item['Item Name']}</p>
                    <p><b>Category:</b> {item['Category']}</p>
                    <p><b>Quantity:</b> {item['Quantity']}</p>
                    <p><b>Location:</b> {item['Location']}</p>
                    <p><b>Drawer:</b> {item['Drawer/Shelf']}</p>
                    </div>
                """, unsafe_allow_html=True)
            
            with col2:
                if item['Image Path'] and os.path.exists(item['Image Path']):
                    image = Image.open(item['Image Path'])
                    st.image(image, caption="Current Image")
            
            st.markdown("---")
            
            with st.form("edit_form"):
                col1, col2 = st.columns(2)
                
                with col1:
                    new_name = st.text_input("Item Name", value=item['Item Name'])
                    new_category = st.selectbox(
                        "Category",
                        ["Chemical", "Sample", "Book", "Equipment", "Reagent", "Tool", "Other"],
                        index=["Chemical", "Sample", "Book", "Equipment", "Reagent", "Tool", "Other"].index(item['Category'])
                    )
                    new_quantity = st.number_input("Quantity", min_value=0, value=int(item['Quantity']))
                
                with col2:
                    new_location = st.text_input("Location", value=item['Location'])
                    new_drawer = st.text_input("Drawer/Shelf", value=item['Drawer/Shelf'])
                    new_notes = st.text_area("Notes", value=item['Notes'], height=100)
                
                st.markdown("---")
                new_image = st.file_uploader(
                    "Update image (optional)",
                    type=["jpg", "jpeg", "png", "gif"],
                    key="edit_image"
                )
                
                col1, col2, col3 = st.columns(3)
                
                with col1:
                    if st.form_submit_button("💾 Update Item"):
                        update_item(index, new_name, new_category, new_quantity, new_location, new_drawer, new_notes, new_image)
                        st.success("✅ Item updated successfully!")
                
                with col2:
                    if st.form_submit_button("🗑️ Delete Item"):
                        delete_item(index)
                        st.success("✅ Item deleted successfully!")
                        st.rerun()
                
                with col3:
                    st.form_submit_button("❌ Cancel")
    else:
        st.info("📭 No items in inventory. Go to 'Add Item' to start!")

# Bulk Import
elif page == "📤 Bulk Import":
    st.markdown("<h2>📤 Bulk Import Data</h2>", unsafe_allow_html=True)
    
    st.markdown("""
        ### 📝 Upload CSV File
        Create a CSV file with columns: `Item Name`, `Category`, `Quantity`, `Location`, `Drawer/Shelf`, `Notes`
        
        **Example:**
        | Item Name | Category | Quantity | Location | Drawer/Shelf | Notes |
        |-----------|----------|----------|----------|--------------|-------|
        | Sodium Chloride | Chemical | 100 | Lab A | Drawer 1 | Salt |
        | Petri Dish | Equipment | 50 | Lab B | Shelf 2 | Sterile |
    """)
    
    uploaded_csv = st.file_uploader(
        "Choose CSV file to import",
        type=["csv"],
        key="bulk_import"
    )
    
    if uploaded_csv is not None:
        try:
            df = pd.read_csv(uploaded_csv)
            
            # Validate columns
            required_cols = ['Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf']
            missing_cols = [col for col in required_cols if col not in df.columns]
            
            if missing_cols:
                st.error(f"❌ Missing columns: {', '.join(missing_cols)}")
            else:
                st.subheader("✅ Preview of Data to Import")
                st.dataframe(df.head(10), use_container_width=True)
                
                st.warning(f"⚠️ You are about to import {len(df)} items. This action cannot be undone!")
                
                if st.button("✅ Confirm Import", key="confirm_import"):
                    for idx, row in df.iterrows():
                        add_item(
                            name=row['Item Name'],
                            category=row.get('Category', 'Other'),
                            quantity=int(row.get('Quantity', 1)),
                            location=row['Location'],
                            drawer=row['Drawer/Shelf'],
                            notes=row.get('Notes', '')
                        )
                    
                    st.balloons()
                    st.success(f"✅ Successfully imported {len(df)} items!")
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
    else:
        st.info("📁 Upload a CSV file to import bulk data")

# Export
elif page == "📥 Export":
    st.markdown("<h2>📥 Export Data</h2>", unsafe_allow_html=True)
    
    if len(st.session_state.data) > 0:
        # Export to CSV
        csv_data = st.session_state.data[['ID', 'Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf', 'Date Added', 'Notes']].to_csv(index=False)
        
        st.download_button(
            label="📥 Download as CSV",
            data=csv_data,
            file_name=f"lab_inventory_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv",
            mime="text/csv",
            use_container_width=True
        )
        
        st.markdown("---")
        st.subheader("📊 Data Preview")
        st.dataframe(
            st.session_state.data[['ID', 'Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf', 'Date Added']],
            use_container_width=True
        )
        
        st.markdown("---")
        st.subheader("📈 Export Statistics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Items", len(st.session_state.data))
        with col2:
            st.metric("Total Quantity", int(st.session_state.data['Quantity'].sum()))
        with col3:
            st.metric("Categories", st.session_state.data['Category'].nunique())
    else:
        st.info("📭 No data to export yet.")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray; padding: 20px;'>
    <p>🧪 Lab Inventory Pro v2.0 | Made with ❤️ using Streamlit</p>
    <p>All your data is stored locally and never shared</p>
    </div>
""", unsafe_allow_html=True)
