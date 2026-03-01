"""
ARES Chart Data Extractor - API Interception Method
Captures API responses that contain chart data
"""

from playwright.sync_api import sync_playwright
import json
import time
from datetime import datetime
import os
import logging

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/api_extractor_{datetime.now():%Y%m%d}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load config
def load_config():
    with open('config.json', 'r') as f:
        return json.load(f)

config = load_config()
COOKIES_FILE = os.path.expanduser(config['paths']['cookies_file'])

# Storage for captured API responses
captured_data = {
    'api_calls': [],
    'throughput_data': None,
    'hours_data': None
}

# ============================================
# 🌐 NETWORK INTERCEPTION
# ============================================

def setup_network_interception(page):
    """
    Set up network request/response capturing
    """
    logger.info("Setting up network interception...")
    
    def handle_response(response):
        """Capture all API responses"""
        url = response.url
        
        # Log all API calls
        if '/api/' in url or 'graphql' in url or response.headers.get('content-type', '').startswith('application/json'):
            logger.info(f"API Call: {response.request.method} {url}")
            
            try:
                # Try to get JSON response
                if response.status == 200:
                    body = response.json()
                    
                    # Store the response
                    captured_data['api_calls'].append({
                        'url': url,
                        'method': response.request.method,
                        'status': response.status,
                        'data': body
                    })
                    
                    logger.info(f"  ✓ Captured JSON data (size: {len(str(body))} chars)")
                    
                    # Try to identify what data this is
                    if isinstance(body, dict):
                        # Look for throughput-related data
                        if any(key in str(body).lower() for key in ['throughput', 'cumulative', 'daily']):
                            logger.info("  📊 Possible throughput data!")
                            captured_data['throughput_data'] = body
                        
                        # Look for hours-related data
                        if any(key in str(body).lower() for key in ['planned', 'actual', 'hours']):
                            logger.info("  ⏰ Possible hours data!")
                            captured_data['hours_data'] = body
                    
            except Exception as e:
                # Not JSON or error parsing
                pass
    
    # Attach the response handler
    page.on("response", handle_response)
    logger.info("✓ Network interception active")


def extract_from_captured_data(target_throughput_date="Feb 16", target_hours_date="2026-03-17"):
    """
    Extract specific values from captured API data
    """
    logger.info("\n" + "="*60)
    logger.info("📊 ANALYZING CAPTURED DATA")
    logger.info("="*60)
    
    results = {
        'throughput': None,
        'hours': None,
        'debug_info': {
            'total_api_calls': len(captured_data['api_calls']),
            'found_throughput_api': captured_data['throughput_data'] is not None,
            'found_hours_api': captured_data['hours_data'] is not None
        }
    }
    
    logger.info(f"Total API calls captured: {len(captured_data['api_calls'])}")
    
    # Save all captured data for inspection
    debug_file = f'logs/captured_api_data_{datetime.now():%Y%m%d_%H%M%S}.json'
    with open(debug_file, 'w') as f:
        json.dump(captured_data, f, indent=2)
    logger.info(f"All captured data saved to: {debug_file}")
    
    # Extract throughput for specific date
    if captured_data['throughput_data']:
        logger.info("\n📊 Searching throughput data...")
        data = captured_data['throughput_data']
        
        # Try different data structures
        # Common patterns:
        # 1. Array of objects: [{date: 'Feb 16', value: 205}, ...]
        # 2. Object with dates as keys: {'Feb 16': 205, ...}
        # 3. Nested structure: {data: [...], labels: [...]}
        
        logger.info(f"Throughput data structure: {type(data)}")
        logger.info(f"Sample: {str(data)[:500]}")
        
        # Try to find the target date
        throughput_value = search_for_value(data, target_throughput_date)
        
        if throughput_value:
            results['throughput'] = {
                'date': target_throughput_date,
                'value': throughput_value
            }
            logger.info(f"✓ Found throughput for {target_throughput_date}: {throughput_value}")
        else:
            logger.warning(f"✗ Could not find {target_throughput_date} in throughput data")
    
    # Extract hours for specific date
    if captured_data['hours_data']:
        logger.info("\n⏰ Searching hours data...")
        data = captured_data['hours_data']
        
        logger.info(f"Hours data structure: {type(data)}")
        logger.info(f"Sample: {str(data)[:500]}")
        
        # Search for the date and extract planned/actual (handling cumulative data)
        hours_value = search_for_hours(data, target_hours_date)
        
        if hours_value:
            results['hours'] = hours_value
            logger.info(f"✓ Found hours for {target_hours_date}:")
            logger.info(f"  Planned (daily): {hours_value.get('planned_daily_hours')}h")
            logger.info(f"  Actual (daily): {hours_value.get('actual_daily_hours')}h")
            logger.info(f"  Planned (cumulative): {hours_value.get('planned_cumulative_hours')}h")
            logger.info(f"  Actual (cumulative): {hours_value.get('actual_cumulative_hours')}h")
            if 'calculation' in hours_value:
                logger.info(f"  Method: {hours_value['calculation']['method']}")
        else:
            logger.warning(f"✗ Could not find {target_hours_date} in hours data")
    
    return results


def search_for_value(data, target_date):
    """
    Recursively search for a date and its associated value
    """
    import re
    
    # Normalize the target date for comparison
    # "Feb 16" could be "2/16", "Feb 16", "2026-02-16", etc.
    date_variants = [
        target_date,
        target_date.replace(" ", ""),
        target_date.lower(),
    ]
    
    if isinstance(data, dict):
        # Check if any key matches our date
        for key, value in data.items():
            key_str = str(key).lower()
            if any(variant.lower() in key_str for variant in date_variants):
                if isinstance(value, (int, float)):
                    return value
            
            # Recursively search nested structures
            result = search_for_value(value, target_date)
            if result:
                return result
    
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, dict):
                # Check if this object has a date field matching our target
                for key, value in item.items():
                    if 'date' in str(key).lower() or 'label' in str(key).lower():
                        if any(variant.lower() in str(value).lower() for variant in date_variants):
                            # Found the date! Now find the value
                            for val_key in ['value', 'count', 'total', 'cumulative']:
                                if val_key in item:
                                    return item[val_key]
            
            # Recursively search
            result = search_for_value(item, target_date)
            if result:
                return result
    
    return None


def search_for_hours(data, target_date):
    """
    Search for planned and actual hours for a specific date
    Handles the API structure:
    {
      "dates": ["2026-01-01", "2026-01-02", ...],
      "planned": [0, 102, 204, ...],  // cumulative minutes
      "actual": [0, 54, 108, ...]     // cumulative minutes
    }
    
    Args:
        data: API response data (dict or list)
        target_date: Target date string (e.g., "2026-03-17")
    
    Returns:
        dict with daily planned and actual hours, or None
    """
    from datetime import datetime, timedelta
    
    # Find the dates, planned, and actual arrays
    dates_array = None
    planned_array = None
    actual_array = None
    
    def find_arrays(obj):
        """Recursively search for the dates/planned/actual arrays"""
        nonlocal dates_array, planned_array, actual_array
        
        if isinstance(obj, dict):
            # Look for the exact structure we expect
            if 'dates' in obj and 'planned' in obj:
                dates_array = obj['dates']
                planned_array = obj['planned']
                actual_array = obj.get('actual')  # Actual might not always exist
                logger.info(f"  Found data structure: {len(dates_array)} dates")
                return
            
            # Recursively search
            for value in obj.values():
                find_arrays(value)
                if dates_array:  # Stop once found
                    return
        
        elif isinstance(obj, list):
            for item in obj:
                find_arrays(item)
                if dates_array:
                    return
    
    # Search for the arrays
    find_arrays(data)
    
    if not dates_array or not planned_array:
        logger.warning("  Could not find dates/planned/actual arrays")
        return None
    
    try:
        # Find the index of our target date
        target_index = None
        for i, date in enumerate(dates_array):
            if target_date in str(date):
                target_index = i
                break
        
        if target_index is None:
            logger.warning(f"  Date {target_date} not found in dates array")
            return None
        
        logger.info(f"  Found {target_date} at index {target_index}")
        
        # Get cumulative values
        planned_cumulative = planned_array[target_index]
        actual_cumulative = actual_array[target_index] if actual_array else None
        
        # Get previous day's cumulative values (for calculating daily)
        planned_previous = planned_array[target_index - 1] if target_index > 0 else 0
        actual_previous = actual_array[target_index - 1] if actual_array and target_index > 0 else 0
        
        # Show the previous day for context
        previous_date = dates_array[target_index - 1] if target_index > 0 else "N/A"
        
        # Log detailed calculation
        logger.info("\n" + "  " + "="*50)
        logger.info("  📊 CALCULATION BREAKDOWN")
        logger.info("  " + "="*50)
        logger.info(f"  Target date: {target_date} (index {target_index})")
        logger.info(f"  Previous date: {previous_date} (index {target_index - 1})")
        logger.info("")
        logger.info("  PLANNED HOURS:")
        logger.info(f"    Cumulative at {target_date}: {planned_cumulative} minutes")
        logger.info(f"    Cumulative at {previous_date}: {planned_previous} minutes")
        logger.info(f"    Daily calculation: {planned_cumulative} - {planned_previous} = {planned_cumulative - planned_previous} minutes")
        logger.info(f"    Convert to hours: {planned_cumulative - planned_previous} ÷ 60 = {round((planned_cumulative - planned_previous) / 60, 1)} hours")
        
        if actual_cumulative is not None:
            logger.info("")
            logger.info("  ACTUAL HOURS:")
            logger.info(f"    Cumulative at {target_date}: {actual_cumulative} minutes")
            logger.info(f"    Cumulative at {previous_date}: {actual_previous} minutes")
            logger.info(f"    Daily calculation: {actual_cumulative} - {actual_previous} = {actual_cumulative - actual_previous} minutes")
            logger.info(f"    Convert to hours: {actual_cumulative - actual_previous} ÷ 60 = {round((actual_cumulative - actual_previous) / 60, 1)} hours")
        else:
            logger.info("")
            logger.info("  ACTUAL HOURS: No data available")
        logger.info("  " + "="*50 + "\n")
        
        # Calculate daily values (in minutes)
        planned_daily_minutes = planned_cumulative - planned_previous
        actual_daily_minutes = actual_cumulative - actual_previous if actual_cumulative is not None else None
        
        # Convert to hours (round to 1 decimal place)
        planned_daily_hours = round(planned_daily_minutes / 60, 1)
        actual_daily_hours = round(actual_daily_minutes / 60, 1) if actual_daily_minutes is not None else None
        
        # Also convert cumulative to hours
        planned_cumulative_hours = round(planned_cumulative / 60, 1)
        actual_cumulative_hours = round(actual_cumulative / 60, 1) if actual_cumulative is not None else None
        
        # Return results
        result = {
            'date': target_date,
            'planned_daily_hours': planned_daily_hours,
            'actual_daily_hours': actual_daily_hours,
            'planned_cumulative_hours': planned_cumulative_hours,
            'actual_cumulative_hours': actual_cumulative_hours,
            'planned_daily_minutes': planned_daily_minutes,
            'actual_daily_minutes': actual_daily_minutes,
            'planned_cumulative_minutes': planned_cumulative,
            'actual_cumulative_minutes': actual_cumulative,
            'calculation': {
                'method': 'cumulative_subtraction',
                'note': f'Daily value = Cumulative(index {target_index}) - Cumulative(index {target_index - 1})',
                'units': 'minutes converted to hours'
            }
        }
        return result
        
    except Exception as e:
        logger.error(f"  Error processing hours data: {e}")
        import traceback
        logger.error(traceback.format_exc())
    
    return None


# ============================================
# 🚀 MAIN FUNCTION
# ============================================

def main():
    """Extract chart data via API interception"""
    
    logger.info("="*60)
    logger.info("📊 ARES API DATA EXTRACTOR")
    logger.info("="*60)
    logger.info("Method: Network request interception")
    logger.info("="*60)
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page()
        
        # Set up network interception BEFORE loading the page
        setup_network_interception(page)
        
        # Load cookies
        if os.path.exists(COOKIES_FILE):
            with open(COOKIES_FILE, 'r') as f:
                context.add_cookies(json.load(f))
            logger.info("✓ Loaded cookies")
        
        # Navigate to ARES
        logger.info("\nNavigating to ARES...")
        page.goto("https://ares.frostdesigngroup.com/projects")
        
        logger.info("Waiting for initial API calls...")
        time.sleep(5)
        
        # Find and click "GCash: Design Support 2026"
        logger.info("\nFinding Design Support 2026 project...")
        
        project = page.locator('text="GCash: Design Support 2026"').first
        
        if project.count() == 0:
            logger.error("Project not found")
            browser.close()
            return
        
        logger.info("✓ Found project")
        
        # Expand project (this will trigger API calls for chart data!)
        logger.info("Expanding project (watch for API calls)...")
        project.click()
        
        # Wait for API calls to complete
        logger.info("Waiting for chart data to load...")
        time.sleep(8)  # Give enough time for all API calls
        
        # Take screenshot
        page.screenshot(path='logs/api_chart_view.png')
        logger.info("Screenshot saved: logs/api_chart_view.png")
        
        # Analyze captured data
        results = extract_from_captured_data(
            target_throughput_date="Feb 16",
            target_hours_date="2026-03-17"
        )
        
        # Compile final results
        final_results = {
            'project': 'GCash: Design Support 2026',
            'timestamp': datetime.now().isoformat(),
            'method': 'API interception',
            'data': results,
            'debug': results['debug_info']
        }
        
        # Save results
        output_file = f'logs/api_chart_data_{datetime.now():%Y%m%d_%H%M%S}.json'
        with open(output_file, 'w') as f:
            json.dump(final_results, f, indent=2)
        
        logger.info("\n" + "="*60)
        logger.info("📊 FINAL RESULTS")
        logger.info("="*60)
        logger.info(f"Throughput ({results['throughput']['date'] if results['throughput'] else 'N/A'}): {results['throughput']['value'] if results['throughput'] else 'Not found'}")
        
        if results['hours']:
            logger.info(f"\nHours ({results['hours']['date']}):")
            logger.info(f"  📅 Daily Values:")
            logger.info(f"    Planned: {results['hours'].get('planned_daily_hours')}h")
            logger.info(f"    Actual:  {results['hours'].get('actual_daily_hours')}h")
            logger.info(f"  📊 Cumulative Values:")
            logger.info(f"    Planned: {results['hours'].get('planned_cumulative_hours')}h")
            logger.info(f"    Actual:  {results['hours'].get('actual_cumulative_hours')}h")
        else:
            logger.info(f"\nHours (2026-03-17): Not found")
        
        logger.info(f"\nResults saved to: {output_file}")
        logger.info(f"Raw API data: logs/captured_api_data_*.json")
        logger.info("="*60)
        
        # Keep browser open for inspection
        logger.info("\nBrowser will close in 15 seconds...")
        time.sleep(15)
        
        browser.close()
        return final_results


if __name__ == "__main__":
    try:
        result = main()
        print(f"\n✅ Extraction complete!")
        print(f"\nCheck the logs folder for:")
        print(f"  - api_chart_data_*.json (final results)")
        print(f"  - captured_api_data_*.json (all API responses)")
        print(f"\nYou can manually inspect the captured data to find the exact structure!")
    except Exception as e:
        logger.error(f"Failed: {e}")
        import traceback
        traceback.print_exc()