import streamlit as st
import pandas as pd
import os
from datetime import datetime
import uuid
from PIL import Image
import sqlite3
from pathlib import Path

# Page config
st.set_page_config(
    page_title="🧪 Lab Inventory Pro",
    layout="wide",
    initial_sidebar_state="expanded",
    menu_items={
        'Get Help': 'https://streamlit.io',
        'Report a bug': "https://github.com",
        'About': "Lab Inventory Management System v2.1"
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

# Database paths
DB_FILE = "lab_inventory.db"
IMAGES_DIR = "item_images"

# Create images directory if it doesn't exist
if not os.path.exists(IMAGES_DIR):
    os.makedirs(IMAGES_DIR)

# Initialize SQLite Database
def init_database():
    """Initialize SQLite database with tables"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    c.execute('''
        CREATE TABLE IF NOT EXISTS items (
            id TEXT PRIMARY KEY,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            quantity INTEGER NOT NULL,
            location TEXT NOT NULL,
            drawer TEXT NOT NULL,
            date_added TEXT NOT NULL,
            notes TEXT,
            image_path TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    conn.commit()
    conn.close()

# Initialize database on app start
init_database()

def load_data_from_db():
    """Load all items from SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    c = conn.cursor()
    
    c.execute('SELECT * FROM items ORDER BY created_at DESC')
    rows = c.fetchall()
    conn.close()
    
    data = []
    for row in rows:
        data.append({
            'ID': row['id'],
            'Item Name': row['item_name'],
            'Category': row['category'],
            'Quantity': row['quantity'],
            'Location': row['location'],
            'Drawer/Shelf': row['drawer'],
            'Date Added': row['date_added'],
            'Notes': row['notes'],
            'Image Path': row['image_path']
        })
    
    return pd.DataFrame(data)

def save_item_to_db(item_id, name, category, quantity, location, drawer, notes, image_path=''):
    """Save item to SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    c.execute('''
        INSERT INTO items (id, item_name, category, quantity, location, drawer, date_added, notes, image_path)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (item_id, name, category, quantity, location, drawer, 
          datetime.now().strftime('%Y-%m-%d %H:%M'), notes, image_path))
    
    conn.commit()
    conn.close()

def update_item_in_db(item_id, name, category, quantity, location, drawer, notes, image_path=None):
    """Update item in SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    if image_path:
        c.execute('''
            UPDATE items 
            SET item_name=?, category=?, quantity=?, location=?, drawer=?, notes=?, image_path=?
            WHERE id=?
        ''', (name, category, quantity, location, drawer, notes, image_path, item_id))
    else:
        c.execute('''
            UPDATE items 
            SET item_name=?, category=?, quantity=?, location=?, drawer=?, notes=?
            WHERE id=?
        ''', (name, category, quantity, location, drawer, notes, item_id))
    
    conn.commit()
    conn.close()

def delete_item_from_db(item_id):
    """Delete item from SQLite database"""
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    
    # Get image path before deleting
    c.execute('SELECT image_path FROM items WHERE id=?', (item_id,))
    row = c.fetchone()
    
    if row and row[0] and os.path.exists(row[0]):
        os.remove(row[0])
    
    c.execute('DELETE FROM items WHERE id=?', (item_id,))
    conn.commit()
    conn.close()

def generate_item_id():
    """Generate unique item ID"""
    return f"LAB-{uuid.uuid4().hex[:8].upper()}"

def add_item(name, category, quantity, location, drawer, notes, image=None):
    """Add new item with optional image"""
    item_id = generate_item_id()
    image_path = ''
    
    # Save image if provided
    if image is not None:
        image_filename = f"{item_id}_{name.replace(' ', '_')}.png"
        image_path = os.path.join(IMAGES_DIR, image_filename)
        with open(image_path, "wb") as f:
            f.write(image.getbuffer())
    
    # Save to database
    save_item_to_db(item_id, name, category, quantity, location, drawer, notes, image_path)
    return item_id

def get_suggestions(query, df):
    """Get item name suggestions based on query"""
    if len(query) < 1:
        return []
    suggestions = df[
        df['Item Name'].str.contains(query, case=False, na=False)
    ]['Item Name'].unique().tolist()
    return suggestions[:5]

# Load data from database
data = load_data_from_db()

# Header
st.markdown("""
    <h1>🧪 LAB INVENTORY PRO</h1>
    <p style='text-align: center; color: white; font-size: 18px;'>
    Advanced Laboratory Data Management System (v2.1 - Permanent Storage)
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
    total_items = len(data)
    st.metric("Total Items", total_items)
    
    if len(data) > 0:
        st.metric("Total Quantity", int(data['Quantity'].sum()))
    
    st.markdown("---")
    st.markdown("### 💾 Storage Info")
    st.info("✅ **Permanent Storage**\nAll data saved in secure database.\nNo data loss on app restart!")

# Dashboard
if page == "📊 Dashboard":
    st.markdown("<h2>📊 Dashboard</h2>", unsafe_allow_html=True)
    
    if len(data) > 0:
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            st.metric(
                "🧬 Total Items",
                len(data),
                delta="items"
            )
        
        with col2:
            categories = data['Category'].nunique()
            st.metric(
                "📂 Categories",
                categories,
                delta="types"
            )
        
        with col3:
            locations = data['Location'].nunique()
            st.metric(
                "📍 Locations",
                locations,
                delta="places"
            )
        
        with col4:
            total_qty = data['Quantity'].sum()
            st.metric(
                "📦 Total Quantity",
                int(total_qty),
                delta="units"
            )
        
        st.markdown("---")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.subheader("📊 Items by Category")
            category_counts = data['Category'].value_counts()
            st.bar_chart(category_counts)
        
        with col2:
            st.subheader("📍 Items by Location")
            location_counts = data['Location'].value_counts()
            st.bar_chart(location_counts)
        
        st.markdown("---")
        st.subheader("🆕 Recently Added Items")
        recent_items = data.head(5)[['ID', 'Item Name', 'Category', 'Quantity', 'Date Added']]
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
                item_id = add_item(name, category, quantity, location, drawer, notes, uploaded_image)
                st.balloons()
                st.markdown(f"""
                    <div style='background-color: #d4edda; border-left: 5px solid #28a745; padding: 15px; border-radius: 5px; margin: 10px 0;'>
                    <h3 style='color: #155724; margin-top: 0;'>✅ Success!</h3>
                    <p style='color: #155724; margin-bottom: 0;'>Item '<b>{name}</b>' (ID: <b>{item_id}</b>) has been added to your inventory!</p>
                    <p style='color: #155724; margin-bottom: 0;'>✅ Data saved permanently to database</p>
                    </div>
                """, unsafe_allow_html=True)
                st.rerun()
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
        suggestions = get_suggestions(search_query, data)
        if suggestions:
            st.write("💡 **Suggestions:**")
            cols = st.columns(len(suggestions))
            for idx, sugg in enumerate(suggestions):
                with cols[idx]:
                    if st.button(sugg, key=f"sugg_{sugg}", use_container_width=True):
                        search_query = sugg
        
        # Search results
        mask = (
            data['Item Name'].str.contains(search_query, case=False, na=False) |
            data['Location'].str.contains(search_query, case=False, na=False) |
            data['ID'].str.contains(search_query, case=False, na=False) |
            data['Drawer/Shelf'].str.contains(search_query, case=False, na=False)
        )
        results = data[mask]
        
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
    
    if len(data) > 0:
        # Filters
        col1, col2, col3 = st.columns(3)
        
        with col1:
            filter_category = st.multiselect(
                "📂 Filter by Category",
                data['Category'].unique()
            )
        
        with col2:
            filter_location = st.multiselect(
                "📍 Filter by Location",
                data['Location'].unique()
            )
        
        with col3:
            sort_by = st.selectbox(
                "📊 Sort by",
                ["Item Name", "Quantity", "Date Added", "Category"]
            )
        
        # Apply filters
        filtered_data = data.copy()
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
                       for idx, row in data.iterrows()]
        selected_item = st.selectbox("Select item to manage:", item_options)
        
        if selected_item:
            item_id = selected_item.split(" - ")[0].replace("🆔 ", "")
            # Find item
            item = data[data['ID'] == item_id].iloc[0]
            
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
                        image_path = None
                        if new_image is not None:
                            image_filename = f"{item_id}_{new_name.replace(' ', '_')}.png"
                            image_path = os.path.join(IMAGES_DIR, image_filename)
                            with open(image_path, "wb") as f:
                                f.write(new_image.getbuffer())
                        
                        update_item_in_db(item_id, new_name, new_category, new_quantity, new_location, new_drawer, new_notes, image_path)
                        st.success("✅ Item updated successfully!")
                        st.rerun()
                
                with col2:
                    if st.form_submit_button("🗑️ Delete Item"):
                        delete_item_from_db(item_id)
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
                    st.success(f"✅ Successfully imported {len(df)} items! All data saved permanently.")
                    st.rerun()
        except Exception as e:
            st.error(f"❌ Error reading file: {str(e)}")
    else:
        st.info("📁 Upload a CSV file to import bulk data")

# Export
elif page == "📥 Export":
    st.markdown("<h2>📥 Export Data</h2>", unsafe_allow_html=True)
    
    if len(data) > 0:
        # Export to CSV
        csv_data = data[['ID', 'Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf', 'Date Added', 'Notes']].to_csv(index=False)
        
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
            data[['ID', 'Item Name', 'Category', 'Quantity', 'Location', 'Drawer/Shelf', 'Date Added']],
            use_container_width=True
        )
        
        st.markdown("---")
        st.subheader("📈 Export Statistics")
        col1, col2, col3 = st.columns(3)
        
        with col1:
            st.metric("Total Items", len(data))
        with col2:
            st.metric("Total Quantity", int(data['Quantity'].sum()))
        with col3:
            st.metric("Categories", data['Category'].nunique())
    else:
        st.info("📭 No data to export yet.")

# Footer
st.markdown("---")
st.markdown("""
    <div style='text-align: center; color: gray; padding: 20px;'>
    <p>🧪 Lab Inventory Pro v2.1 | Permanent Database Storage ✅</p>
    <p>All your data is stored in a secure SQLite database and never lost</p>
    <p>Made with ❤️ using Streamlit | Free & Open Source</p>
    </div>
""", unsafe_allow_html=True)
