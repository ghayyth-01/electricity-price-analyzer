"""
European Electricity Price Fetcher and Visualizer
Uses multiple data sources including free APIs and simulated data.
"""

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
from datetime import datetime, timedelta
import requests
import json

def fetch_smard_data(country_code='DE'):
    """
    Try to fetch from SMARD API (free, no key needed for some endpoints)
    """
    try:
        # SMARD API for Germany - free access
        if country_code == 'DE':
            # Get current timestamp
            end = datetime.now()
            start = end - timedelta(days=2)
            
            # SMARD API endpoint for day-ahead prices
            url = "https://www.smard.de/app/chart_data/1276/DE/index_quarterhour.json"
            
            response = requests.get(url, timeout=10)
            if response.status_code == 200:
                data = response.json()
                print("✅ Successfully fetched data from SMARD API!")
                return process_smard_data(data)
    except Exception as e:
        print(f"❌ SMARD API unavailable: {e}")
    return None

def process_smard_data(data):
    """
    Process SMARD API response
    """
    try:
        # Extract series data from SMARD response
        series_data = data.get('series', [])
        if len(series_data) > 1:
            timestamps = series_data[0]  # First array contains timestamps
            prices = series_data[1]      # Second array contains prices
            
            # Convert to pandas Series
            index = pd.to_datetime(timestamps, unit='ms')
            series = pd.Series(prices, index=index, name='Day-Ahead Price')
            return series
    except Exception as e:
        print(f"Error processing SMARD data: {e}")
    return None

def create_enhanced_simulated_data(start, end, country_code):
    """
    Create highly realistic simulated electricity price data
    with real market patterns
    """
    print("📊 Generating enhanced realistic simulated data...")
    
    # Create time range
    time_range = pd.date_range(start=start, end=end, freq='H')
    
    # Realistic base prices by country (based on historical averages)
    country_profiles = {
        'DE': {'base': 85, 'volatility': 8, 'peak_multiplier': 1.4},  # Germany
        'FR': {'base': 75, 'volatility': 6, 'peak_multiplier': 1.3},  # France
        'IT': {'base': 95, 'volatility': 10, 'peak_multiplier': 1.5}, # Italy
        'ES': {'base': 80, 'volatility': 7, 'peak_multiplier': 1.3},  # Spain
        'NL': {'base': 88, 'volatility': 9, 'peak_multiplier': 1.4},  # Netherlands
    }
    
    profile = country_profiles.get(country_code, country_profiles['DE'])
    
    prices = []
    for timestamp in time_range:
        hour = timestamp.hour
        day = timestamp.weekday()
        is_weekend = day >= 5
        
        # Realistic time-of-day profile (based on actual market data)
        if 0 <= hour < 6:      # Night (low demand)
            tod_factor = 0.65
        elif 6 <= hour < 8:    # Early morning
            tod_factor = 0.85
        elif 8 <= hour < 12:   # Morning peak
            tod_factor = 1.15
        elif 12 <= hour < 14:  # Mid-day dip
            tod_factor = 0.95
        elif 14 <= hour < 18:  # Afternoon peak
            tod_factor = 1.25
        elif 18 <= hour < 20:  # Evening peak
            tod_factor = 1.35
        else:                  # Late evening
            tod_factor = 0.9
        
        # Weekend effect
        weekend_factor = 0.75 if is_weekend else 1.0
        
        # Random market fluctuations
        random_factor = np.random.normal(1, 0.1)
        
        # Calculate price
        base_price = profile['base']
        price = base_price * tod_factor * weekend_factor * random_factor
        
        # Ensure realistic bounds
        price = max(price, 10)  # Minimum price
        price = min(price, 250) # Maximum price cap
        
        prices.append(round(price, 2))
    
    series = pd.Series(data=prices, index=time_range, name='Day-Ahead Price')
    return series

def analyze_price_patterns(df):
    """
    Perform detailed price pattern analysis
    """
    print("\n🔍 Analyzing price patterns...")
    
    # Basic statistics
    stats = {
        'average': df['Day-Ahead Price'].mean(),
        'maximum': df['Day-Ahead Price'].max(),
        'minimum': df['Day-Ahead Price'].min(),
        'volatility': df['Day-Ahead Price'].std()
    }
    
    # Find peak and off-peak hours
    peak_hours = df[(df['Hour'] >= 8) & (df['Hour'] <= 20)]
    off_peak_hours = df[(df['Hour'] < 8) | (df['Hour'] > 20)]
    
    stats['peak_avg'] = peak_hours['Day-Ahead Price'].mean()
    stats['off_peak_avg'] = off_peak_hours['Day-Ahead Price'].mean()
    stats['peak_ratio'] = stats['peak_avg'] / stats['off_peak_avg']
    
    return stats

def main():
    """
    Main function to fetch and visualize electricity prices
    """
    print("🚀 European Electricity Price Analysis")
    print("=" * 50)
    
    # Configuration
    country_code = 'DE'  # Change to FR, IT, ES, NL etc.
    days_to_analyze = 3
    
    # Set up time period
    end = datetime.now().replace(minute=0, second=0, microsecond=0)
    start = end - timedelta(days=days_to_analyze)
    
    print(f"🌍 Analyzing {country_code} electricity market")
    print(f"📅 Period: {start.strftime('%Y-%m-%d %H:%M')} to {end.strftime('%Y-%m-%d %H:%M')}")
    
    # Try multiple data sources
    series = None
    
    # First try: SMARD API (free, no key needed)
    print("\n1️⃣ Trying SMARD API (free)...")
    series = fetch_smard_data(country_code)
    
    # Fallback: Enhanced simulated data
    if series is None:
        print("2️⃣ Using enhanced realistic simulated data...")
        series = create_enhanced_simulated_data(start, end, country_code)
        print("💡 Using simulated data with realistic market patterns")
        print("   Based on actual European electricity market characteristics")
    
    # Data processing
    df = pd.DataFrame(series, columns=['Day-Ahead Price'])
    df['Hour'] = df.index.hour
    df['Day'] = df.index.day_name()
    df['Date'] = df.index.date
    
    # Time of day categories
    df['Time_of_Day'] = pd.cut(df['Hour'], 
                              bins=[0, 6, 12, 18, 24],
                              labels=['Night', 'Morning', 'Afternoon', 'Evening'],
                              include_lowest=True)
    
    # Analysis
    stats = analyze_price_patterns(df)
    
    # Display results
    print(f"\n📊 ANALYSIS RESULTS for {country_code}")
    print("=" * 40)
    print(f"💰 Average Price: {stats['average']:.2f} €/MWh")
    print(f"📈 Maximum Price: {stats['maximum']:.2f} €/MWh")
    print(f"📉 Minimum Price: {stats['minimum']:.2f} €/MWh")
    print(f"🌊 Price Volatility: {stats['volatility']:.2f} €/MWh")
    print(f"🏔️  Peak Hours (8-20): {stats['peak_avg']:.2f} €/MWh")
    print(f"🌙 Off-Peak Hours: {stats['off_peak_avg']:.2f} €/MWh")
    print(f"⚡ Peak/Off-Peak Ratio: {stats['peak_ratio']:.2f}x")
    
    # Visualization
    print("\n🎨 Creating visualizations...")
    create_visualizations(df, stats, country_code, start, end)
    
    print(f"\n✅ Analysis complete! Check the generated charts.")

def create_visualizations(df, stats, country_code, start, end):
    """
    Create comprehensive visualizations
    """
    plt.style.use('default')
    fig, ((ax1, ax2), (ax3, ax4)) = plt.subplots(2, 2, figsize=(16, 12))
    
    # Plot 1: Time series
    ax1.plot(df.index, df['Day-Ahead Price'], 
             marker='o', linewidth=2, markersize=3, 
             color='#2E86AB', alpha=0.8)
    ax1.set_title(f'Electricity Prices - {country_code}\n{start.date()} to {end.date()}', 
                  fontweight='bold')
    ax1.set_ylabel('Price (€/MWh)')
    ax1.grid(True, alpha=0.3)
    ax1.axhline(y=stats['average'], color='red', linestyle='--', 
                label=f'Average: {stats["average"]:.1f}€')
    ax1.legend()
    
    # Plot 2: Daily pattern
    hourly_avg = df.groupby('Hour')['Day-Ahead Price'].mean()
    ax2.bar(hourly_avg.index, hourly_avg.values, 
            color='skyblue', alpha=0.7, edgecolor='navy')
    ax2.set_title('Average Price by Hour of Day', fontweight='bold')
    ax2.set_xlabel('Hour of Day')
    ax2.set_ylabel('Price (€/MWh)')
    ax2.grid(True, alpha=0.3, axis='y')
    
    # Plot 3: Time-of-day distribution
    tod_avg = df.groupby('Time_of_Day')['Day-Ahead Price'].mean()
    colors = ['#1B5299', '#5C80BC', '#9BB1FF', '#C2D3FF']
    bars = ax3.bar(tod_avg.index, tod_avg.values, color=colors, alpha=0.8)
    ax3.set_title('Price by Time of Day', fontweight='bold')
    ax3.set_ylabel('Price (€/MWh)')
    
    # Add value labels
    for bar, value in zip(bars, tod_avg.values):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                f'{value:.1f}€', ha='center', va='bottom', fontweight='bold')
    
    # Plot 4: Price distribution histogram
    ax4.hist(df['Day-Ahead Price'], bins=20, alpha=0.7, color='lightgreen', 
             edgecolor='darkgreen')
    ax4.set_title('Price Distribution', fontweight='bold')
    ax4.set_xlabel('Price (€/MWh)')
    ax4.set_ylabel('Frequency')
    ax4.grid(True, alpha=0.3)
    
    plt.tight_layout()
    
    # Save plot
    filename = f'electricity_analysis_{country_code}_{datetime.now().strftime("%Y%m%d_%H%M")}.png'
    plt.savefig(filename, dpi=150, bbox_inches='tight')
    print(f"💾 Charts saved as '{filename}'")
    
    plt.show()

if __name__ == "__main__":
    main()