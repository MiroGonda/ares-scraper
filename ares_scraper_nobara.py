"""
ARES Scraper - Local Version for Nobara Linux
Sync API (no async/await)
Production-ready with config file support
"""

from playwright.sync_api import sync_playwright
import json
import time
from datetime import datetime
import os
import re
import logging

# ============================================
# 🔧 CONFIGURATION
# ============================================

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(f'logs/scraper_{datetime.now():%Y%m%d}.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Load configuration
def load_config():
    """Load configuration from config.json"""
    try:
        with open('config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.error("config.json not found! Create it from config.example.json")
        raise
    except json.JSONDecodeError as e:
        logger.error(f"Invalid JSON in config.json: {e}")
        raise

# Load config
config = load_config()

# Extract configuration values
GOOGLE_EMAIL = config['credentials']['google_email']
GOOGLE_PASSWORD = config['credentials']['google_password']
TARGET_PROJECT = config['project']['target_project']
COOKIES_FILE = os.path.expanduser(config['paths']['cookies_file'])
OUTPUT_FOLDER = os.path.expanduser(config['paths']['output_folder'])
HEADLESS = config['browser'].get('headless', False)
TIMEOUT = config['browser'].get('timeout', 30000)

logger.info(f"Configuration loaded")
logger.info(f"Target project: {TARGET_PROJECT}")
logger.info(f"Cookies: {COOKIES_FILE}")
logger.info(f"Output: {OUTPUT_FOLDER}")

# ============================================
# 🌐 AUTHENTICATION
# ============================================

def handle_google_login(page):
    """
    Handle Google SSO login with CAPTCHA support
    Returns: True if successful, False otherwise
    """
    logger.info("Navigating to ARES...")
    page.goto("https://ares.frostdesigngroup.com/projects", timeout=TIMEOUT)
    time.sleep(3)
    
    current_url = page.url
    logger.info(f"Current URL: {current_url}")
    
    # Check if login needed
    needs_login = (
        "login" in current_url.lower() or 
        "accounts.google.com" in current_url or
        page.locator('text=/Sign in with Google/i').count() > 0
    )
    
    if not needs_login:
        logger.info("Already logged in!")
        return True
    
    logger.info("Login required - starting Google SSO flow...")
    
    # Click Sign in with Google
    try:
        page.click('text=/Sign in with Google/i', timeout=5000)
        time.sleep(3)
        logger.info("Clicked 'Sign in with Google'")
    except:
        logger.warning("Could not find Google sign-in button, might already be on Google login page")
    
    # ========================================
    # EMAIL PAGE
    # ========================================
    logger.info("Entering email...")
    try:
        email_input = page.locator('input[type="email"]:not([aria-hidden="true"])').first
        email_input.wait_for(state='visible', timeout=10000)
        email_input.fill(GOOGLE_EMAIL)
        time.sleep(1)
        
        # Click Next
        try:
            next_button = page.locator('button:has-text("Next"), #identifierNext').first
            if next_button.count() > 0:
                next_button.click()
                logger.info("Clicked 'Next' after email")
        except:
            email_input.press("Enter")
            logger.info("Pressed Enter after email")
        
        time.sleep(5)
        
    except Exception as e:
        logger.error(f"Email page error: {e}")
        return False
    
    # ========================================
    # CAPTCHA DETECTION
    # ========================================
    logger.info("Checking for CAPTCHA...")
    time.sleep(2)
    
    has_captcha = page.locator('text=/reCAPTCHA/i, text=/Type the text/i').count() > 0
    
    if has_captcha:
        logger.warning("="*60)
        logger.warning("🔐 CAPTCHA DETECTED!")
        logger.warning("="*60)
        logger.warning("Please solve the CAPTCHA in the browser window")
        logger.warning("The script will wait up to 3 minutes for you...")
        logger.warning("="*60)
        
        # Wait for password field (indicates CAPTCHA solved)
        try:
            page.wait_for_selector(
                'input[type="password"]:visible',
                timeout=180000  # 3 minutes
            )
            logger.info("CAPTCHA appears to be solved!")
        except:
            logger.error("Timeout waiting for CAPTCHA - proceeding anyway...")
        
        time.sleep(2)
    else:
        logger.info("No CAPTCHA detected")
    
    # ========================================
    # PASSWORD PAGE
    # ========================================
    logger.info("Entering password...")
    
    # Multiple selectors for password field (from our learning!)
    password_selectors = [
        'input[type="password"][name="Passwd"]',
        'input[type="password"]:not([aria-hidden="true"]):visible',
        'input[name="password"]:not([aria-hidden="true"])',
        '#password input[type="password"]',
        'input[type="password"]:visible'
    ]
    
    password_entered = False
    for i, selector in enumerate(password_selectors, 1):
        try:
            pwd_input = page.locator(selector).first
            if pwd_input.is_visible():
                pwd_input.fill(GOOGLE_PASSWORD)
                time.sleep(1)
                logger.info(f"Password entered (selector #{i})")
                password_entered = True
                
                # Click Next
                try:
                    next_button = page.locator('button:has-text("Next"), #passwordNext').first
                    if next_button.count() > 0:
                        next_button.click()
                        logger.info("Clicked 'Next' after password")
                except:
                    pwd_input.press("Enter")
                    logger.info("Pressed Enter after password")
                
                break
        except:
            continue
    
    if not password_entered:
        logger.error("Could not enter password - please enter manually")
        logger.info("Waiting 30 seconds for manual password entry...")
        time.sleep(30)
    
    # ========================================
    # CHECK FOR 2FA
    # ========================================
    logger.info("Checking for 2FA prompt...")
    time.sleep(3)
    
    # Check if we're on 2FA page
    has_2fa = (
        "2-step" in page.url.lower() or
        "verification" in page.url.lower() or
        page.locator('text=/verify/i, text=/2-step/i, text=/authenticate/i').count() > 0
    )
    
    if has_2fa:
        logger.warning("="*60)
        logger.warning("🔐 2FA DETECTED!")
        logger.warning("="*60)
        logger.warning("Please verify on your other device")
        logger.warning("The script will wait up to 2 minutes for you...")
        logger.warning("="*60)
        
        # Wait for redirect to ARES (2FA verified)
        try:
            page.wait_for_url("**/ares.frostdesigngroup.com/**", timeout=120000)
            logger.info("✓ 2FA verified! Redirected to ARES")
        except:
            logger.warning("Timeout waiting for 2FA - checking current state...")
    else:
        logger.info("No 2FA detected")
    
    # ========================================
    # WAIT FOR REDIRECT TO ARES
    # ========================================
    logger.info("Waiting for redirect to ARES...")
    time.sleep(5)
    
    # Check if we're on ARES
    if "ares.frostdesigngroup.com" in page.url:
        logger.info("Successfully redirected to ARES!")
        
        # Give page time to load
        time.sleep(3)
        
        # Verify we're logged in - check for multiple indicators
        try:
            # Check for any of these indicators
            is_logged_in = (
                page.locator('text=/TOTAL PROJECTS/i').count() > 0 or
                page.locator('text=/PROJECT/i').count() > 0 or
                page.locator('text=/PLANNED HOURS/i').count() > 0 or
                page.locator('text=/ACTUAL HOURS/i').count() > 0 or
                page.locator('text=/WITH PLANNED/i').count() > 0
            )
            
            if is_logged_in:
                logger.info("✓ Projects page loaded successfully!")
                return True
            else:
                logger.warning("Page loaded but projects not visible - may still be loading...")
                time.sleep(5)
                # Check again
                is_logged_in = (
                    page.locator('text=/TOTAL PROJECTS/i').count() > 0 or
                    page.locator('text=/PROJECT/i').count() > 0
                )
                if is_logged_in:
                    logger.info("✓ Projects page now loaded!")
                    return True
                else:
                    logger.warning("Projects still not visible - proceeding anyway")
                    return True  # Proceed anyway, might be a different layout
        except Exception as e:
            logger.warning(f"Verification check failed: {e}")
            logger.info("Proceeding anyway - you may be logged in")
            return True
    else:
        logger.error(f"Not on ARES - current URL: {page.url}")
        return False


# ============================================
# 📊 DATA EXTRACTION
# ============================================

def list_all_projects(page):
    """
    List all visible projects for debugging
    Returns: List of project names
    """
    logger.info("Listing all visible projects...")
    time.sleep(2)
    
    try:
        client_patterns = ['GCash', 'GABC', 'Frost', 'ACME']
        found_projects = []
        
        for pattern in client_patterns:
            elements = page.locator(f'text=/{pattern}/i').all()
            for elem in elements:
                try:
                    text = elem.inner_text()
                    # Filter: must be reasonable length and not duplicate
                    if text and 10 < len(text) < 200 and text not in found_projects:
                        found_projects.append(text)
                        logger.info(f"  • {text[:80]}")
                except:
                    continue
        
        if not found_projects:
            logger.warning("No projects found - page might not be loaded")
        
        return found_projects
        
    except Exception as e:
        logger.error(f"Error listing projects: {e}")
        return []


def find_project(page, project_name):
    """
    Find project with multiple strategies
    Returns: (found: bool, element: Locator)
    """
    logger.info(f"Searching for project: {project_name}")
    time.sleep(2)
    
    # Strategy 1: Exact match
    try:
        exact = page.locator(f'text="{project_name}"').first
        if exact.count() > 0:
            logger.info("✓ Found (exact match)")
            return True, exact
    except:
        pass
    
    # Strategy 2: Partial match (without prefix)
    if ": " in project_name:
        search_text = project_name.split(": ", 1)[1]
        try:
            partial = page.locator(f'text="{search_text}"').first
            if partial.count() > 0:
                logger.info(f"✓ Found (partial match: {search_text})")
                return True, partial
        except:
            pass
    
    # Strategy 3: Case-insensitive regex
    try:
        regex_pattern = project_name.replace(" ", r"\s*")
        regex = page.locator(f'text=/{regex_pattern}/i').first
        if regex.count() > 0:
            logger.info("✓ Found (regex match)")
            return True, regex
    except:
        pass
    
    logger.error(f"✗ Project not found: {project_name}")
    return False, None


def extract_process_cards_active(page):
    """
    Extract ACTIVE count from PROCESS CARDS section
    Returns: int or None
    """
    logger.info("Extracting PROCESS CARDS data...")
    time.sleep(2)
    
    try:
        # Find PROCESS CARDS section
        section = page.locator('text=/PROCESS CARDS/i').first
        
        if section.count() == 0:
            logger.error("PROCESS CARDS section not found")
            return None
        
        logger.info("✓ PROCESS CARDS section found")
        
        # Get container with all the data
        container = section.locator('../..')
        text = container.inner_text()
        
        # Debug: Print full text to see structure
        logger.info(f"Full section text:\n{text}")
        
        lines = text.split('\n')
        logger.info(f"Total lines: {len(lines)}")
        for idx, line in enumerate(lines):
            logger.info(f"  Line {idx}: '{line}'")
        
        # Strategy 1: Look for number on same line as ACTIVE
        for line in lines:
            if 'ACTIVE' in line.upper():
                numbers = re.findall(r'\d+', line)
                if numbers:
                    active = int(numbers[0])
                    logger.info(f"✓ ACTIVE count (same line): {active}")
                    return active
        
        # Strategy 2: Look for ACTIVE label, number might be on previous line
        for i, line in enumerate(lines):
            if 'ACTIVE' in line.upper() and i > 0:
                numbers = re.findall(r'\d+', lines[i-1])
                if numbers:
                    # If multiple numbers, take middle one (index 1)
                    if len(numbers) >= 2:
                        active = int(numbers[1])
                    else:
                        active = int(numbers[0])
                    logger.info(f"✓ ACTIVE count (previous line): {active}")
                    return active
        
        # Strategy 3: Look for ACTIVE label, number might be on next line
        for i, line in enumerate(lines):
            if 'ACTIVE' in line.upper() and i < len(lines) - 1:
                numbers = re.findall(r'\d+', lines[i+1])
                if numbers:
                    active = int(numbers[0])
                    logger.info(f"✓ ACTIVE count (next line): {active}")
                    return active
        
        # Strategy 4: Find the pattern BACKLOG X ACTIVE Y DONE Z
        full_text = ' '.join(lines)
        # Look for pattern: number, then ACTIVE (with possible whitespace)
        pattern = r'(\d+)\s*ACTIVE'
        match = re.search(pattern, full_text, re.IGNORECASE)
        if match:
            active = int(match.group(1))
            logger.info(f"✓ ACTIVE count (pattern match): {active}")
            return active
        
        # Strategy 5: Look specifically for structure with BACKLOG/ACTIVE/DONE
        # Pattern: BACKLOG then number, ACTIVE then number, DONE then number
        backlog_pattern = r'BACKLOG.*?(\d+)'
        active_pattern = r'ACTIVE.*?(\d+)'
        done_pattern = r'DONE.*?(\d+)'
        
        active_match = re.search(active_pattern, full_text, re.IGNORECASE)
        if active_match:
            active = int(active_match.group(1))
            logger.info(f"✓ ACTIVE count (regex pattern): {active}")
            return active
        
        logger.error("Could not parse ACTIVE count with any strategy")
        logger.error(f"Full text was:\n{text}")
        return None
        
    except Exception as e:
        logger.error(f"Error extracting ACTIVE count: {e}")
        import traceback
        logger.error(traceback.format_exc())
        return None


# ============================================
# 💾 COOKIE MANAGEMENT
# ============================================

def save_cookies(context):
    """Save cookies for future use"""
    try:
        os.makedirs(os.path.dirname(COOKIES_FILE), exist_ok=True)
        cookies = context.cookies()
        with open(COOKIES_FILE, 'w') as f:
            json.dump(cookies, f, indent=2)
        logger.info(f"✓ Cookies saved to: {COOKIES_FILE}")
        return True
    except Exception as e:
        logger.error(f"Failed to save cookies: {e}")
        return False


def load_cookies(context):
    """Load saved cookies"""
    try:
        if not os.path.exists(COOKIES_FILE):
            logger.info("No saved cookies found")
            return False
        
        with open(COOKIES_FILE, 'r') as f:
            cookies = json.load(f)
        
        context.add_cookies(cookies)
        logger.info(f"✓ Loaded cookies from: {COOKIES_FILE}")
        return True
    except Exception as e:
        logger.error(f"Failed to load cookies: {e}")
        return False


# ============================================
# 💾 SAVE RESULTS
# ============================================

def save_result(data):
    """Save scraping result to JSON file"""
    try:
        os.makedirs(OUTPUT_FOLDER, exist_ok=True)
        
        filename = f"ares_data_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        filepath = os.path.join(OUTPUT_FOLDER, filename)
        
        with open(filepath, 'w') as f:
            json.dump(data, f, indent=2)
        
        logger.info(f"✓ Data saved to: {filepath}")
        return filepath
    except Exception as e:
        logger.error(f"Failed to save result: {e}")
        return None


# ============================================
# 🚀 MAIN SCRAPER
# ============================================

def main():
    """Main scraper function"""
    
    logger.info("="*60)
    logger.info("🦞 ARES SCRAPER - LOCAL VERSION")
    logger.info("="*60)
    logger.info(f"Target: {TARGET_PROJECT}")
    logger.info(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    logger.info(f"Headless: {HEADLESS}")
    logger.info("="*60)
    
    with sync_playwright() as p:
        # Launch browser
        logger.info("Launching browser...")
        browser = p.chromium.launch(
            headless=HEADLESS,
            args=[
                '--start-maximized',
                '--disable-gpu',
                '--no-sandbox'
            ] if not HEADLESS else [
                '--no-sandbox',
                '--disable-dev-shm-usage'
            ]
        )
        
        # Create context
        context = browser.new_context(
            viewport={'width': 1920, 'height': 1080} if HEADLESS else None,
            no_viewport=not HEADLESS
        )
        
        page = context.new_page()
        
        # Load cookies
        cookies_loaded = load_cookies(context)
        
        # Login
        if not handle_google_login(page):
            logger.error("Login failed!")
            page.screenshot(path='logs/login_failed.png')
            logger.info("Screenshot saved: logs/login_failed.png")
            browser.close()
            return None
        
        # Save cookies for next time
        save_cookies(context)
        
        # List all projects (for debugging)
        list_all_projects(page)
        
        # Find target project
        found, project_elem = find_project(page, TARGET_PROJECT)
        
        if not found:
            logger.error(f"Project not found: {TARGET_PROJECT}")
            page.screenshot(path='logs/project_not_found.png')
            logger.info("Screenshot saved: logs/project_not_found.png")
            browser.close()
            return None
        
        # Expand project
        logger.info("Expanding project...")
        try:
            project_elem.click()
            time.sleep(3)
            logger.info("✓ Project expanded")
        except Exception as e:
            logger.error(f"Failed to expand project: {e}")
        
        # Save screenshot after expansion
        page.screenshot(path='logs/after_expand.png')
        logger.info("Screenshot saved: logs/after_expand.png")
        
        # Extract data
        active_count = extract_process_cards_active(page)
        
        if active_count is not None:
            logger.info("="*60)
            logger.info("✅ SUCCESS!")
            logger.info("="*60)
            logger.info(f"Process Cards ACTIVE: {active_count}")
            logger.info("="*60)
            
            # Prepare result
            result = {
                'project': TARGET_PROJECT,
                'process_cards_active': active_count,
                'timestamp': datetime.now().isoformat(),
                'date': datetime.now().strftime('%Y-%m-%d'),
                'time': datetime.now().strftime('%H:%M:%S'),
                'scraped_from': 'local'
            }
            
            # Save result
            filepath = save_result(result)
            
            if not HEADLESS:
                logger.info("Browser will close in 5 seconds...")
                time.sleep(5)
            
            browser.close()
            return result
        else:
            logger.error("Failed to extract ACTIVE count")
            page.screenshot(path='logs/extraction_failed.png')
            logger.info("Screenshot saved: logs/extraction_failed.png")
            
            if not HEADLESS:
                logger.info("Browser will stay open for 30 seconds for inspection...")
                time.sleep(30)
            
            browser.close()
            return None


# ============================================
# 🎯 ENTRY POINT
# ============================================

if __name__ == "__main__":
    try:
        result = main()
        
        if result:
            print(f"\n🎉 Success! Active count: {result['process_cards_active']}")
            print(f"Data saved to: {OUTPUT_FOLDER}")
            exit(0)
        else:
            print("\n😞 Scraping failed - check logs/scraper_*.log for details")
            exit(1)
            
    except KeyboardInterrupt:
        logger.info("\n\n⚠️  Interrupted by user")
        exit(130)
    except Exception as e:
        logger.error(f"\n\n❌ Unexpected error: {e}")
        import traceback
        logger.error(traceback.format_exc())
        exit(1)