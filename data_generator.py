import pandas as pd
import numpy as np
import os
import random
from datetime import datetime, timedelta

def generate_traffic_data(num_records=5000):
    np.random.seed(42)
    random.seed(42)

    # Generate dates over the last 2 years
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365 * 2)
    
    dates = [start_date + timedelta(seconds=random.randint(0, int((end_date - start_date).total_seconds()))) for _ in range(num_records)]
    
    locations = ['Intersection A', 'Highway 50', 'Main Street', 'Downtown Blvd', 'Industrial Road', 'Suburban Lane']
    weather_conditions = ['Clear', 'Rain', 'Fog', 'Snow', 'Cloudy']
    severities = ['Minor', 'Moderate', 'Severe', 'Fatal']
    causes = ['Speeding', 'Distracted Driving', 'Weather', 'DUI', 'Mechanical Failure', 'Running Red Light']
    
    data = {
        'Date': [d.strftime('%Y-%m-%d') for d in dates],
        'Time': [d.strftime('%H:%M:%S') for d in dates],
        'Hour': [d.hour for d in dates],
        'Location': np.random.choice(locations, num_records, p=[0.2, 0.3, 0.15, 0.2, 0.05, 0.1]),
        'Weather': np.random.choice(weather_conditions, num_records, p=[0.5, 0.2, 0.1, 0.05, 0.15]),
        'Severity': np.random.choice(severities, num_records, p=[0.6, 0.3, 0.08, 0.02]),
        'Vehicles_Involved': np.random.poisson(lam=1.8, size=num_records).clip(1, 6),
        'Casualties': np.random.poisson(lam=0.5, size=num_records).clip(0, 10),
        'Cause': np.random.choice(causes, num_records, p=[0.3, 0.3, 0.1, 0.1, 0.05, 0.15])
    }
    
    df = pd.DataFrame(data)
    
    # Induce some correlations
    # E.g., Weather='Snow' or 'Rain' -> higher casualties
    df.loc[df['Weather'].isin(['Snow', 'Rain']), 'Casualties'] += np.random.poisson(1, size=len(df.loc[df['Weather'].isin(['Snow', 'Rain'])]))
    # DUI -> higher severity
    # Speeding on Highway 50
    
    os.makedirs('data', exist_ok=True)
    df.to_csv('data/traffic_accidents.csv', index=False)
    print("Successfully generated data/traffic_accidents.csv")

def append_random_record():
    import time
    
    locations = ['Intersection A', 'Highway 50', 'Main Street', 'Downtown Blvd', 'Industrial Road', 'Suburban Lane']
    weather_conditions = ['Clear', 'Rain', 'Fog', 'Snow', 'Cloudy']
    severities = ['Minor', 'Moderate', 'Severe', 'Fatal']
    causes = ['Speeding', 'Distracted Driving', 'Weather', 'DUI', 'Mechanical Failure', 'Running Red Light']
    
    d = datetime.now()
    location = random.choices(locations, weights=[0.2, 0.3, 0.15, 0.2, 0.05, 0.1])[0]
    weather = random.choices(weather_conditions, weights=[0.5, 0.2, 0.1, 0.05, 0.15])[0]
    severity = random.choices(severities, weights=[0.6, 0.3, 0.08, 0.02])[0]
    vehicles = min(6, max(1, np.random.poisson(lam=1.8)))
    casualties = min(10, max(0, np.random.poisson(lam=0.5)))
    cause = random.choices(causes, weights=[0.3, 0.3, 0.1, 0.1, 0.05, 0.15])[0]
    
    if weather in ['Snow', 'Rain']:
        casualties += np.random.poisson(1)
        
    new_record = pd.DataFrame([{
        'Date': d.strftime('%Y-%m-%d'),
        'Time': d.strftime('%H:%M:%S'),
        'Hour': d.hour,
        'Location': location,
        'Weather': weather,
        'Severity': severity,
        'Vehicles_Involved': vehicles,
        'Casualties': casualties,
        'Cause': cause
    }])
    
    file_path = 'data/traffic_accidents.csv'
    # append to csv
    new_record.to_csv(file_path, mode='a', header=not os.path.exists(file_path), index=False)
    print(f"Appended new record at {d.strftime('%Y-%m-%d %H:%M:%S')}")

if __name__ == '__main__':
    import sys
    if '--live' in sys.argv:
        print("Starting live data simulation... Press Ctrl+C to stop.")
        while True:
            import time
            append_random_record()
            time.sleep(3) # add a new record every 3 seconds
    else:
        generate_traffic_data()
