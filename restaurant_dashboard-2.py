"""
Restaurant Dashboard Application
Student: Jada Williams
ITOM6265 - Homework 2
"""

import streamlit as st
import mysql.connector
import pandas as pd
import folium
from streamlit_folium import st_folium

# ============================================================================
# BLOCK 1: PAGE CONFIGURATION
# ============================================================================
st.set_page_config(
    page_title="Restaurant Dashboard - Jada Williams",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================================================
# BLOCK 2: CUSTOM CSS STYLING (Customization #1)
# ============================================================================
st.markdown("""
    <style>
    .main-header {
        font-size: 2.5rem;
        color: #FF6B6B;
        text-align: center;
        padding: 1rem;
        background: linear-gradient(90deg, #FFE66D 0%, #FF6B6B 100%);
        border-radius: 10px;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #FF6B6B;
    }
    </style>
""", unsafe_allow_html=True)

# ============================================================================
# BLOCK 3: DATABASE CONNECTION
# ============================================================================
@st.cache_resource
def get_database_connection():
    """Create and cache database connection"""
    try:
        connection = mysql.connector.connect(
            host='db-mysql-itom-do-user-28250611-0.j.db.ondigitalocean.com',
            port=25060,
            user='restaurant_readonly',
            password='SecurePassword123!',
            database='restaurant'
        )
        return connection
    except mysql.connector.Error as err:
        st.error(f"❌ Database connection failed: {err}")
        return None

# ============================================================================
# BLOCK 4: HELPER FUNCTIONS
# ============================================================================
def get_vote_range():
    """Get min and max votes from database"""
    conn = get_database_connection()
    if conn:
        cursor = conn.cursor()
        cursor.execute("SELECT MIN(votes), MAX(votes) FROM restaurants WHERE votes IS NOT NULL")
        min_votes, max_votes = cursor.fetchone()
        cursor.close()
        return int(min_votes) if min_votes else 0, int(max_votes) if max_votes else 1000
    return 0, 1000

def search_restaurants(name_pattern, vote_min, vote_max):
    """Search restaurants by name and vote range"""
    conn = get_database_connection()
    if not conn:
        return None
    
    cursor = conn.cursor()
    
    # Build SQL query with filters
    query = """
        SELECT name, votes, city
        FROM restaurants
        WHERE votes BETWEEN %s AND %s
    """
    params = [vote_min, vote_max]
    
    # Add name filter if provided
    if name_pattern:
        query += " AND name LIKE %s"
        params.append(f"%{name_pattern}%")
    
    query += " ORDER BY votes DESC"
    
    cursor.execute(query, params)
    results = cursor.fetchall()
    cursor.close()
    
    # Convert to DataFrame
    if results:
        df = pd.DataFrame(results, columns=['Restaurant Name', 'Votes', 'City'])
        return df
    return None

def get_restaurant_locations():
    """Get restaurant locations for map"""
    conn = get_database_connection()
    if not conn:
        return None
    
    query = """
        SELECT name, latitude, longitude
        FROM restaurants
        WHERE latitude IS NOT NULL 
        AND longitude IS NOT NULL
    """
    
    df = pd.read_sql(query, conn)
    return df

# ============================================================================
# BLOCK 5: SIDEBAR NAVIGATION
# ============================================================================
st.sidebar.title("🍽️ Navigation")
st.sidebar.markdown("---")
page = st.sidebar.radio(
    "Select a page:",
    ["📋 HW Summary", "🔍 Database Search", "🗺️ Interactive Map"]
)

# Test database connection
conn = get_database_connection()
if conn:
    st.sidebar.success("✅ Database connected successfully!")
else:
    st.sidebar.error("❌ Database connection failed")

# ============================================================================
# TAB 1: HW SUMMARY
# ============================================================================
if page == "📋 HW Summary":
    st.markdown('<h1 class="main-header">Restaurant Dashboard - Homework Summary</h1>', unsafe_allow_html=True)
    
    # Customization #1: Using columns for layout
    col1, col2 = st.columns([1, 2])
    
    with col1:
        st.image("https://api.dicebear.com/7.x/initials/svg?seed=JW", width=200)
    
    with col2:
        st.markdown("## 👩‍💻 Student Information")
        st.markdown("**Name:** Jada Williams")
        st.markdown("**Course:** ITOM6265")
        st.markdown("**Assignment:** Homework 2 - Restaurant Dashboard")
        st.markdown("**Date:** November 2025")
    
    st.markdown("---")
    
    # Project Overview
    st.markdown("## 📊 Project Overview")
    st.info("""
    This interactive dashboard provides comprehensive restaurant data analysis and visualization:
    - **Database Search**: Filter restaurants by name and vote count
    - **Interactive Map**: Visualize restaurant locations across London
    - **Real-time Data**: Connected to live MySQL database
    """)
    
    # Customizations Section
    st.markdown("## 🎨 Customizations Implemented")
    
    # Using containers (Customization #1)
    with st.container():
        st.markdown("### 1. Enhanced Layout with Columns")
        st.success("✅ Used multi-column layouts throughout the application for better organization and visual appeal")
    
    with st.container():
        st.markdown("### 2. Custom Map Tiles")
        st.success("✅ Implemented CartoDB Positron tiles for a clean, professional map appearance")
    
    with st.container():
        st.markdown("### 3. Styled Data Display")
        st.success("✅ Added custom CSS styling, gradient headers, colored metrics, and formatted tables with highlights")
    
    st.markdown("---")
    
    # Technical Stack
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown("**🐍 Python**")
        st.markdown("Core Language")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown("**🗄️ MySQL**")
        st.markdown("Database")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="metric-card">', unsafe_allow_html=True)
        st.markdown("**📊 Streamlit**")
        st.markdown("Web Framework")
        st.markdown('</div>', unsafe_allow_html=True)

# ============================================================================
# TAB 2: DATABASE SEARCH
# ============================================================================
elif page == "🔍 Database Search":
    st.markdown('<h1 class="main-header">Restaurant Database Search</h1>', unsafe_allow_html=True)
    
    st.markdown("### 🔎 Search Filters")
    
    # Get vote range from database
    min_votes, max_votes = get_vote_range()
    
    # Customization #1: Using columns for input layout
    col1, col2 = st.columns(2)
    
    with col1:
        name_input = st.text_input(
            "Restaurant Name",
            placeholder="Enter restaurant name (e.g., Dishoom)",
            help="Leave empty to show all restaurants"
        )
    
    with col2:
        vote_range = st.slider(
            "Vote Range",
            min_value=min_votes,
            max_value=max_votes,
            value=(min_votes, max_votes),
            help="Filter restaurants by number of votes"
        )
    
    # Search button
    search_button = st.button("🔍 Get results", type="primary", use_container_width=True)
    
    st.markdown("---")
    
    # Execute search when button is clicked
    if search_button:
        with st.spinner("Searching database..."):
            results_df = search_restaurants(name_input, vote_range[0], vote_range[1])
        
        if results_df is not None and len(results_df) > 0:
            # Display result count in a colored container
            st.success(f"✅ Found **{len(results_df)}** restaurant(s) matching your criteria")
            
            # Customization #3: Enhanced data display with styling
            st.markdown("### 📊 Search Results")
            
            # Style the dataframe
            st.dataframe(
                results_df,
                use_container_width=True,
                hide_index=True,
                column_config={
                    "Restaurant Name": st.column_config.TextColumn(
                        "Restaurant Name",
                        width="large"
                    ),
                    "Votes": st.column_config.NumberColumn(
                        "Votes",
                        format="%d",
                        width="medium"
                    ),
                    "City": st.column_config.TextColumn(
                        "City",
                        width="medium"
                    )
                }
            )
            
            # Show top restaurant
            top_restaurant = results_df.iloc[0]
            st.markdown("### 🏆 Top Restaurant")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Name", top_restaurant['Restaurant Name'])
            with col2:
                st.metric("Votes", f"{top_restaurant['Votes']:,}")
            with col3:
                st.metric("City", top_restaurant['City'])
        else:
            st.warning("⚠️ No restaurants found matching your criteria. Try adjusting your filters.")
    else:
        st.info("👆 Set your filters and click '🔍 Get results' to search the database")

# ============================================================================
# TAB 3: INTERACTIVE MAP
# ============================================================================
elif page == "🗺️ Interactive Map":
    st.markdown('<h1 class="main-header">Restaurant Locations Map</h1>', unsafe_allow_html=True)
    
    # Display button with caption
    map_button = st.button(
        "🗺️ Display map!",
        type="primary",
        use_container_width=True,
        help="Map of restaurants in London. Click on teardrop to check names."
    )
    st.caption("Map of restaurants in London. Click on teardrop to check names.")
    
    if map_button:
        with st.spinner("Loading restaurant locations..."):
            locations_df = get_restaurant_locations()
        
        if locations_df is not None and len(locations_df) > 0:
            # Display map info
            st.success(f"✅ Displaying **{len(locations_df)}** restaurant locations")
            
            # Create map centered on London
            # Customization #2: Using CartoDB Positron tiles
            m = folium.Map(
                location=[51.5074, -0.1278],
                zoom_start=12,
                tiles='CartoDB positron'
            )
            
            # Add markers for each restaurant
            for idx, row in locations_df.iterrows():
                folium.Marker(
                    location=[row['latitude'], row['longitude']],
                    popup=folium.Popup(row['name'], max_width=300),
                    tooltip=row['name'],
                    icon=folium.Icon(color='blue', icon='cutlery', prefix='fa')
                ).add_to(m)
            
            # Display map
            st_folium(m, width=1400, height=600)
            
            # Show statistics
            st.markdown("---")
            st.markdown("### 📍 Location Statistics")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Total Restaurants", len(locations_df))
            with col2:
                st.metric("Average Latitude", f"{locations_df['latitude'].mean():.4f}")
            with col3:
                st.metric("Average Longitude", f"{locations_df['longitude'].mean():.4f}")
        else:
            st.error("❌ No location data available")
    else:
        st.info("👆 Click the '🗺️ Display map!' button to view restaurant locations")

# ============================================================================
# FOOTER
# ============================================================================
st.sidebar.markdown("---")
st.sidebar.markdown("### 📚 About")
st.sidebar.info("""
**Restaurant Dashboard**  
Built with Streamlit & MySQL  
© 2025 Jada Williams
""")
