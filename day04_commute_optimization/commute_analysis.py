import pandas as pd
from datetime import datetime, timedelta
import sqlite3

# Route data based on your real commute
routes_data = [
    {
        'route_id': 1,
        'name': 'Route 1: Piccadilly Direct',
        'departure': '06:17',
        'segments': [
            {'mode': 'Bus 219', 'from': 'Stalybridge', 'to': 'Piccadilly', 'duration': 40},
            {'mode': 'Bus 192', 'from': 'Piccadilly', 'to': 'Hazel Grove', 'duration': 55},  # Using midpoint of 50-60min
            {'mode': 'Walk', 'from': 'Hazel Grove', 'to': 'Work', 'duration': 10}
        ],
        'total_duration': 100,  # 1hr 40min in minutes
        'num_changes': 2,
        'cost_per_trip': 5.00
    },

    {
        'route_id': 2,
        'name': 'Route 2: Via Ashton & Stockport',
        'departure': '06:17',
        'segments': [
            {'mode': 'Bus 219', 'from': 'Stalybridge', 'to': 'Ashton', 'duration': 10},
            {'mode': 'Bus 330', 'from': 'Ashton', 'to': 'Stockport', 'duration': 40},
            {'mode': 'Bus 192', 'from': 'Stockport', 'to': 'Hazel Grove', 'duration': 40},
            {'mode': 'Walk', 'from': 'Hazel Grove', 'to': 'Work', 'duration': 10}
        ],
        'total_duration': 100,  # 1hr 35min - WAIT, you said 1hr 40min?
        'num_changes': 3,
        'cost_per_trip': 5.00
    },
    
    {
        'route_id': 3,
        'name': 'Route 3: Early Start via Ashton & Stockport',
        'departure': '05:55',
        'segments': [
            {'mode': 'Bus 389', 'from': 'Stalybridge', 'to': 'Ashton', 'duration': 20},
            {'mode': 'Bus 330', 'from': 'Ashton', 'to': 'Stockport', 'duration': 40},
            {'mode': 'Bus 192', 'from': 'Stockport', 'to': 'Hazel Grove', 'duration': 40},
            {'mode': 'Walk', 'from': 'Hazel Grove', 'to': 'Work', 'duration': 10}
        ],
        'total_duration': 110,  # 1hr 45min - WAIT, you said 2hr?
        'num_changes': 3,
        'cost_per_trip': 5.00
    }
]

def calculate_arrival_time(departure_str, duration_minutes):
    """
    Calculate arrival time given departure time and journey duration.
    
    Parameters:
    - departure_str: Time as string 'HH:MM' (e.g., '06:17')
    - duration_minutes: Total journey time in minutes
    
    Returns:
    - arrival_time as datetime object
    - arrival_str as formatted string 'HH:MM'
    """
    # Parse departure time (we'll use today's date as placeholder)
    departure = datetime.strptime(departure_str, '%H:%M')
    
    # Add journey duration
    arrival = departure + timedelta(minutes=duration_minutes)
    
    # Format back to string
    arrival_str = arrival.strftime('%H:%M')
    
    return arrival, arrival_str


# Calculate arrival times for each route
for route in routes_data:
    arrival_time, arrival_str = calculate_arrival_time(
        route['departure'], 
        route['total_duration']
    )
    route['arrival'] = arrival_str
    
    # Calculate buffer time before 8:00 AM shift
    shift_start = datetime.strptime('08:00', '%H:%M')
    buffer_minutes = (shift_start - arrival_time).total_seconds() / 60
    route['buffer_minutes'] = int(buffer_minutes)

# Print summary
print("=" * 60)
print("COMMUTE ROUTE COMPARISON")
print("=" * 60)
for route in routes_data:
    print(f"\n{route['name']}")
    print(f"  Depart: {route['departure']} → Arrive: {route['arrival']}")
    print(f"  Duration: {route['total_duration']} min ({route['total_duration']//60}h {route['total_duration']%60}m)")
    print(f"  Buffer before shift: {route['buffer_minutes']} minutes")
    print(f"  Changes: {route['num_changes']}")
    print(f"  Cost: £{route['cost_per_trip']:.2f}")

# Cost analysis over different timeframes
print("\n" + "=" * 60)
print("ANNUAL COST ANALYSIS")
print("=" * 60)

days_per_week = 3
weeks_per_year = 52

for route in routes_data:
    # Calculate costs for different periods
    cost_per_day = route['cost_per_trip'] # Return journey
    cost_per_week = cost_per_day * days_per_week
    cost_per_month = cost_per_week * 4.33  # Average weeks per month
    cost_per_year = cost_per_week * weeks_per_year
    
    # Add to route dictionary
    route['cost_daily_total'] = cost_per_day
    route['cost_weekly'] = cost_per_week
    route['cost_monthly'] = cost_per_month
    route['cost_annual'] = cost_per_year
    
    print(f"\n{route['name']}")
    print(f"  Daily (return): £{cost_per_day:.2f}")
    print(f"  Weekly: £{cost_per_week:.2f}")
    print(f"  Monthly: £{cost_per_month:.2f}")
    print(f"  Annual: £{cost_per_year:.2f}")

# Calculate time costs (your time has value)
print("\n" + "=" * 60)
print("TIME INVESTMENT ANALYSIS")
print("=" * 60)
print("Based on 3 days/week, 52 weeks/year:\n")


for route in routes_data:
    # Total time per day (both ways)
    daily_commute_minutes = route['total_duration'] * 2
    daily_commute_hours = daily_commute_minutes / 60
    
    # Annual time investment
    annual_hours = daily_commute_hours * days_per_week * weeks_per_year
    annual_days = annual_hours / 24  # Convert to full 24-hour days
    
    route['annual_commute_hours'] = annual_hours
    
    print(f"{route['name']}")
    print(f"  Daily commute: {daily_commute_hours:.1f} hours")
    print(f"  Annual total: {annual_hours:.0f} hours ({annual_days:.1f} full days)")
    print(f"  That's {annual_days:.1f} days of your life per year on buses!\n")



# Create SQLite database
print("\n" + "=" * 60)
print("CREATING SQL DATABASE")
print("=" * 60)

# Connect to database (creates file if doesn't exist)
conn = sqlite3.connect('commute_analysis.db')
cursor = conn.cursor()

# Create routes table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS routes (
        route_id INTEGER PRIMARY KEY,
        name TEXT,
        departure_time TEXT,
        arrival_time TEXT,
        total_duration INTEGER,
        buffer_minutes INTEGER,
        num_changes INTEGER,
        cost_per_trip REAL,
        cost_annual REAL,
        annual_commute_hours REAL
    )
''')

# Create segments table (detailed breakdown)
cursor.execute('''
    CREATE TABLE IF NOT EXISTS segments (
        segment_id INTEGER PRIMARY KEY AUTOINCREMENT,
        route_id INTEGER,
        sequence_order INTEGER,
        mode TEXT,
        from_location TEXT,
        to_location TEXT,
        duration INTEGER,
        FOREIGN KEY (route_id) REFERENCES routes(route_id)
    )
''')

# Clear old data first (prevent duplicates)
cursor.execute('DELETE FROM segments')
cursor.execute('DELETE FROM routes')

# Insert route data
for route in routes_data:
    cursor.execute('''
        INSERT OR REPLACE INTO routes VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        route['route_id'],
        route['name'],
        route['departure'],
        route['arrival'],
        route['total_duration'],
        route['buffer_minutes'],
        route['num_changes'],
        route['cost_per_trip'],
        route['cost_annual'],
        route['annual_commute_hours']
    ))
    
    # Insert segment data
    for idx, segment in enumerate(route['segments'], 1):
        cursor.execute('''
            INSERT INTO segments (route_id, sequence_order, mode, from_location, to_location, duration)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            route['route_id'],
            idx,
            segment['mode'],
            segment['from'],
            segment['to'],
            segment['duration']
        ))

# Commit and close
conn.commit()

print("✓ Database created: commute_analysis.db")
print("✓ Tables created: routes, segments")
print(f"✓ Inserted {len(routes_data)} routes")

# Run a test query
cursor.execute('''
    SELECT name, buffer_minutes, annual_commute_hours 
    FROM routes 
    ORDER BY buffer_minutes DESC
''')

print("\nQUICK QUERY - Routes ranked by safety (buffer time):")
for row in cursor.fetchall():
    print(f"  {row[0]}: {row[1]} min buffer, {row[2]:.0f} hours/year")

conn.close()
print("\n✓ Database connection closed")

# ============================================================
# MANUAL SQL QUERIES - Testing the database
# ============================================================

print("\n" + "=" * 60)
print("RUNNING MANUAL SQL QUERIES")
print("=" * 60)

# Reconnect to database
conn = sqlite3.connect('commute_analysis.db')
cursor = conn.cursor()






# Query 1: Your corrected query - routes with low buffer
print("\n1. Routes with buffer < 10 minutes:")
cursor.execute('''
    SELECT name, buffer_minutes, total_duration
    FROM routes
    WHERE buffer_minutes < 10
    ORDER BY total_duration
''')

for row in cursor.fetchall():
    print(f"   {row[0]}: {row[1]} min buffer, {row[2]} min duration")

# Query 2: All segments breakdown
print("\n2. Detailed segment breakdown for all routes:")
cursor.execute('''
    SELECT r.name, s.sequence_order, s.mode, s.from_location, s.to_location, s.duration
    FROM routes r
    JOIN segments s ON r.route_id = s.route_id
    ORDER BY r.route_id, s.sequence_order
''')

current_route = None
for row in cursor.fetchall():
    if row[0] != current_route:
        print(f"\n   {row[0]}:")
        current_route = row[0]
    print(f"      Step {row[1]}: {row[2]} ({row[3]} → {row[4]}) - {row[5]} min")

# Query 3: Walking segments only
print("\n3. All walking segments:")
cursor.execute('''
    SELECT r.name, s.duration
    FROM routes r
    JOIN segments s ON r.route_id = s.route_id
    WHERE s.mode = 'Walk'
''')

for row in cursor.fetchall():
    print(f"   {row[0]}: {row[1]} min walk")

conn.close()
print("\n" + "=" * 60)

# ============================================================
# EXPORT TO CSV FOR TABLEAU
# ============================================================

print("=" * 60)
print("EXPORTING DATA FOR TABLEAU")
print("=" * 60)

# Convert routes to DataFrame
routes_df = pd.DataFrame(routes_data)

# Clean up - keep only the columns we need for visualization
tableau_df = routes_df[[
    'route_id', 'name', 'departure', 'arrival', 
    'total_duration', 'buffer_minutes', 'num_changes',
    'cost_per_trip', 'cost_weekly', 'cost_monthly', 'cost_annual',
    'annual_commute_hours'
]].copy()

# Add calculated columns for Tableau
tableau_df['daily_commute_hours'] = tableau_df['total_duration'] * 2 / 60
tableau_df['annual_commute_days'] = tableau_df['annual_commute_hours'] / 24
tableau_df['is_safe_buffer'] = tableau_df['buffer_minutes'] >= 10

# Export to CSV
tableau_df.to_csv('commute_routes.csv', index=False)
print("✓ Created: commute_routes.csv")

# Also create a segments export
conn = sqlite3.connect('commute_analysis.db')
segments_df = pd.read_sql_query('''
    SELECT r.name as route_name, s.*
    FROM segments s
    JOIN routes r ON s.route_id = r.route_id
    ORDER BY s.route_id, s.sequence_order
''', conn)
conn.close()

segments_df.to_csv('commute_segments.csv', index=False)
print("✓ Created: commute_segments.csv")

print("\nReady for Tableau visualization!")
print("=" * 60)