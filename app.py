from flask import Flask, render_template, jsonify
import pandas as pd
import numpy as np
import os

app = Flask(__name__)

# Load Dataset
DATA_PATH = os.path.join('data', 'traffic_accidents.csv')

def load_data():
    if os.path.exists(DATA_PATH):
        return pd.read_csv(DATA_PATH)
    return pd.DataFrame()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    df = load_data()
    if df.empty:
        return jsonify({"error": "Data not found"}), 404

    total_accidents = len(df)
    total_casualties = int(df['Casualties'].sum())
    avg_vehicles = float(df['Vehicles_Involved'].mean())
    most_common_cause = df['Cause'].mode()[0]
    
    return jsonify({
        "total_accidents": total_accidents,
        "total_casualties": total_casualties,
        "avg_vehicles": round(avg_vehicles, 2),
        "most_common_cause": most_common_cause
    })

@app.route('/api/charts/causes')
def get_causes():
    df = load_data()
    if df.empty: return jsonify({})
    cause_counts = df['Cause'].value_counts().to_dict()
    return jsonify(cause_counts)

@app.route('/api/charts/locations')
def get_locations():
    df = load_data()
    if df.empty: return jsonify({})
    loc_counts = df['Location'].value_counts().to_dict()
    return jsonify(loc_counts)

@app.route('/api/charts/hourly')
def get_hourly():
    df = load_data()
    if df.empty: return jsonify({})
    hourly_counts = df['Hour'].value_counts().sort_index().to_dict()
    return jsonify(hourly_counts)

@app.route('/api/charts/correlations')
def get_correlations():
    df = load_data()
    if df.empty: return jsonify({})
    
    # Simple correlation between explicit numerical columns
    corr = df[['Hour', 'Vehicles_Involved', 'Casualties']].corr()
    
    # We'll map the correlation matrix to a format suitable for the frontend
    labels = corr.columns.tolist()
    data = corr.values.tolist()
    
    return jsonify({
        "labels": labels,
        "matrix": data
    })

if __name__ == '__main__':
    from waitress import serve
    print("Starting server on port 5001...")
    serve(app, host="0.0.0.0", port=5001)
