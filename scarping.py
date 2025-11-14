import csv
import time
import os
import random
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Import Pollstar scraper
try:
    from pollstar_scraper import PollstarScraper
    POLLSTAR_AVAILABLE = True
except ImportError:
    print("Warning: pollstar_scraper.py not found. Pollstar functionality will be disabled.")
    POLLSTAR_AVAILABLE = False

# Initialize Chrome driver
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)


user = "emily@c-ent.com"
password = "YF9!5!vTyPM8gzi"







def human_like_scroll():
    """Perform human-like scrolling with random delays and smooth movement"""
    # Random scroll distance between 400-800 pixels (increased to see agency section)
    scroll_distance = random.randint(400, 800)
    
    # Smooth scrolling with multiple small movements
    steps = random.randint(3, 6)
    for i in range(steps):
        step_distance = scroll_distance // steps
        driver.execute_script(f"window.scrollBy(0, {step_distance});")
        # Random delay between scroll steps (0.1 to 0.3 seconds)
        time.sleep(random.uniform(0.1, 0.3))
    
    # Sometimes scroll back up a little (human behavior)
    if random.random() < 0.3:  # 30% chance
        back_distance = random.randint(50, 150)
        driver.execute_script(f"window.scrollBy(0, -{back_distance});")
        time.sleep(random.uniform(0.2, 0.5))
    
    # Random pause after scrolling (0.5 to 1.5 seconds)
    time.sleep(random.uniform(0.5, 1.5))

def automated_login():
    """Automatically log in to ROSTR using the provided credentials"""
    print("\n" + "="*60)
    print("AUTOMATED ROSTR LOGIN")
    print("="*60)
    print("Logging in automatically...")
    print("="*60 + "\n")
    
    # Navigate to ROSTR sign-in page
    driver.get("https://www.rostr.cc/sign-in")
    
    # Wait for page to load
    time.sleep(3)
    
    # Handle cookie consent popup if present
    try:
        cookie_accept_button = WebDriverWait(driver, 5).until(
            EC.element_to_be_clickable((By.CSS_SELECTOR, "button.iubenda-cs-accept-btn.iubenda-cs-btn-primary"))
        )
        cookie_accept_button.click()
        print("Cookie consent accepted")
        time.sleep(1)
    except TimeoutException:
        print("No cookie consent popup found or already accepted")
    
    try:
        # Wait for the email input field to be present
        email_field = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.CSS_SELECTOR, "input#signIn_email.ant-input.ant-input-lg.inputField_fSFqcA2YBVcI"))
        )
        
        # Clear and fill in the email
        email_field.clear()
        email_field.send_keys(user)
        print("Email entered successfully")
        
        # Wait a moment
        time.sleep(1)
        
        # Find and fill in the password field
        password_field = driver.find_element(By.CSS_SELECTOR, "input#signIn_password.ant-input.ant-input-lg.inputField_fSFqcA2YBVcI")
        password_field.clear()
        password_field.send_keys(password)
        print("Password entered successfully")
        
        # Wait a moment
        time.sleep(1)
        
        # Click the Sign In button
        sign_in_button = driver.find_element(By.CSS_SELECTOR, "button.ant-btn.ant-btn-primary.ant-btn-lg.ant-btn-block")
        sign_in_button.click()
        print("Sign In button clicked")
        
        # Wait for login to complete and redirect
        time.sleep(5)
        
        print("Login completed. Proceeding with scraping...")
        return True
        
    except Exception as e:
        print(f"Error during automated login: {e}")
        return False

def format_artist_name_for_url(artist_name):
    """Convert artist name to ROSTR URL format (lowercase, no spaces)"""
    return artist_name.lower().replace(' ', '').replace('(', '').replace(')', '').replace('&', '').replace('.', '')

def handle_notification_popup():
    """Handle the 'Get notifications' popup if present"""
    try:
        print("  Checking for notification popup...")
        
        # Look for the notification popup close button (X) - try multiple selectors
        close_button = None
        
        # Try the specific ID selector first (from the screenshot)
        try:
            close_button = driver.find_element(By.CSS_SELECTOR, "#pushengage-opt-in-9-close")
            print("    Found close button by ID")
        except NoSuchElementException:
            print("    ID selector failed")
        
        # If not found, try the class selector
        if not close_button:
            try:
                close_button = driver.find_element(By.CSS_SELECTOR, "div.pushengage-opt-in_sleek-opt-in-box_close-icon")
                print("    Found close button by class")
            except NoSuchElementException:
                print("    Class selector failed")
        
        # If still not found, try a more general approach
        if not close_button:
            try:
                close_button = driver.find_element(By.CSS_SELECTOR, "[id*='pushengage-opt-in'][id*='close']")
                print("    Found close button by partial ID")
            except NoSuchElementException:
                print("    Partial ID selector failed")
        
        # Try to find any element with 'close' in the ID or class
        if not close_button:
            try:
                close_button = driver.find_element(By.CSS_SELECTOR, "[id*='close'], [class*='close']")
                print("    Found close button by generic close selector")
            except NoSuchElementException:
                print("    Generic close selector failed")
        
        # If still not found, try to find the popup container and look for close elements within it
        if not close_button:
            try:
                popup_container = driver.find_element(By.CSS_SELECTOR, "[id*='pushengage-opt-in']")
                close_button = popup_container.find_element(By.CSS_SELECTOR, "[id*='close'], [class*='close']")
                print("    Found close button within popup container")
            except NoSuchElementException:
                print("    Popup container approach failed")
        
        if close_button:
            print(f"    Clicking close button: {close_button.get_attribute('outerHTML')[:100]}...")
            close_button.click()
            print("  Notification popup closed")
            time.sleep(1)  # Brief pause after closing
            return True
        else:
            print("  No notification popup close button found")
            return False
            
    except Exception as e:
        print(f"  Error handling notification popup: {e}")
        return False

def check_management_info(artist_name, artist_seen_emails):
    """Check if artist has known management and extract contact info"""
    try:
        # Format artist name for URL
        formatted_name = format_artist_name_for_url(artist_name)
        profile_url = f"https://www.rostr.cc/profile/{formatted_name}/artist/overview"
        
        print(f"Checking profile: {profile_url}")
        driver.get(profile_url)
        
        # Wait for page to load
        time.sleep(3)
        
        # Handle notification popup if present
        handle_notification_popup()
        
        # Scroll down slightly to ensure all content is loaded
        human_like_scroll()
        
        # Check if page exists (look for 404 or error)
        # if "404" in driver.page_source or "not found" in driver.page_source.lower():
        #     print(f"Profile not found for {artist_name}")
        #     return None, None
        
        # Look for the known management section
        try:
            # Wait for the management section to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-intercom-target='profile-known-management']"))
            )
            
            # Check if there's actual management info (not just the section header)
            management_section = driver.find_element(By.CSS_SELECTOR, "[data-intercom-target='profile-known-management']")
            
            # Look for manager names within the section
            manager_elements = management_section.find_elements(By.CSS_SELECTOR, "a.personName_bR1CBq5XvKoS")
            
            if not manager_elements:
                print(f"No management info found for {artist_name}")
                return []
            
            managers = []
            seen_managers = set()  # To prevent duplicate managers by name
            
            for manager_element in manager_elements:
                manager_name = manager_element.text.strip()
                
                # Skip if we've already seen this manager name
                if manager_name in seen_managers:
                    continue
                
                seen_managers.add(manager_name)
                print(f"Found manager: {manager_name}")
                
                # Look for message icon to get email
                email = "NA"
                try:
                    # Find the message icon next to the manager name
                    message_icon = manager_element.find_element(By.XPATH, "following-sibling::span[contains(@class, 'anticon-message')]")
                    
                    # Hover over the message icon to reveal email
                    actions = ActionChains(driver)
                    actions.move_to_element(message_icon).perform()
                    
                    # Wait longer for the popup to appear and load
                    time.sleep(4)  # Increased from 2 to 4 seconds
                    
                    # Look for email in the popup
                    try:
                        # Try to find email in various possible popup locations
                        popup_elements = driver.find_elements(By.CSS_SELECTOR, ".ant-popover-content, .ant-popover-inner, [class*='popover']")
                        
                        for popup in popup_elements:
                            popup_text = popup.text.lower()
                            if '@' in popup_text:
                                # Extract email from popup text
                                lines = popup_text.split('\n')
                                for line in lines:
                                    if '@' in line and '.' in line:
                                        email = line.strip()
                                        break
                                if email != "NA":
                                    break
                        
                        if email == "NA":
                            # Alternative approach: look for email in the page after hover
                            email_elements = driver.find_elements(By.XPATH, "//*[contains(text(), '@')]")
                            for elem in email_elements:
                                text = elem.text
                                if '@' in text and '.' in text:
                                    email = text.strip()
                                    break
                    
                    except Exception as e:
                        print(f"Could not extract email: {e}")
                        email = "NA"
                    
                    # Move mouse away to close popup and prevent interference with next hover
                    actions.move_by_offset(0, -100).perform()
                    time.sleep(1)  # Brief pause to ensure popup closes
                    
                except NoSuchElementException:
                    print("No message icon found for email")
                    email = "NA"
                
                # Check if this email has already been seen across all contacts
                if email != "NA" and email in artist_seen_emails:
                    print(f"  Email {email} already seen - marking as duplicate")
                    email = "DUPLICATE"
                elif email != "NA":
                    artist_seen_emails.add(email)
                
                print(f"Extracted info - Name: {manager_name}, Email: {email}")
                
                # Add manager with region info (default to "Unknown" for management)
                managers.append({
                    'name': manager_name,
                    'email': email,
                    'region': 'Unknown'
                })
            
            return managers
            
        except TimeoutException:
            print(f"Management section not found for {artist_name}")
            return []
            
    except Exception as e:
        print(f"Error processing {artist_name}: {e}")
        return []

def check_agency_info(artist_name, artist_seen_emails):
    """Check if artist has known agency and extract contact info by region"""
    try:
        # Format artist name for URL
        formatted_name = format_artist_name_for_url(artist_name)
        profile_url = f"https://www.rostr.cc/profile/{formatted_name}/artist/overview"
        
        print(f"Checking agency info for: {profile_url}")
        driver.get(profile_url)
        
        # Wait for page to load
        time.sleep(3)
        
        # Handle notification popup if present
        handle_notification_popup()
        
        # Scroll down more to ensure agency section is visible
        human_like_scroll()
        
        # Wait a few seconds for agency content to load after scrolling
        time.sleep(3)
        
        # Look for the known agency section
        try:
            # Wait for the agency section to load
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "[data-intercom-target='profile-known-agency']"))
            )
            
            # Additional wait for agency content to fully load
            time.sleep(2)
            
            # Check if there's actual agency info (not just the section header)
            agency_section = driver.find_element(By.CSS_SELECTOR, "[data-intercom-target='profile-known-agency']")
            
            # Look for agency names within the section
            agency_elements = agency_section.find_elements(By.CSS_SELECTOR, "a.companyLink_Qq1yPm3K_IW3")
            
            if not agency_elements:
                print(f"No agency info found for {artist_name}")
                return []
            
            all_agency_contacts = []
            seen_agents = set()  # To prevent duplicate agents across agencies
            
            # Process each agency
            for agency_element in agency_elements:
                try:
                    # Get agency name
                    agency_name = agency_element.find_element(By.CSS_SELECTOR, "div.companyName_uZqIvvVuSlkC").text.strip()
                    print(f"Found agency: {agency_name}")
                    
                    # Look for territory headers and agents under this agency
                    # Find the parent container that holds this agency and its agents
                    agency_container = agency_element.find_element(By.XPATH, "ancestor::div[contains(@class, 'ant-row')]")
                    
                    # Look for territory headers
                    territory_headers = agency_container.find_elements(By.CSS_SELECTOR, "div.territoriesHeader_buB8lEXLTq4C")
                    
                    if not territory_headers:
                        # If no territory headers, look for agents directly
                        print(f"  No territory headers found, looking for agents directly")
                        # IMPORTANT: Only look for agents that are explicitly labeled as AGENT within the agency section
                        agent_elements = agency_section.find_elements(By.CSS_SELECTOR, "span.personTitle_q_4QkTVs6zmZ")
                        
                        # Filter to only get agents (not managers)
                        for title_element in agent_elements:
                            if title_element.text.strip() == "AGENT":
                                # Find the agent name that follows this title
                                try:
                                    agent_name_element = title_element.find_element(By.XPATH, "following-sibling::a[contains(@class, 'personName_bR1CBq5XvKoS')]")
                                    agent_name = agent_name_element.text.strip()
                                    
                                    # Skip if we've already seen this agent
                                    if agent_name in seen_agents:
                                        continue
                                    
                                    seen_agents.add(agent_name)
                                    print(f"    Agent: {agent_name}")
                                    
                                    # Extract email for this agent
                                    email = extract_agent_email(agent_name_element)
                                    print(f"      Email: {email}")
                                    
                                    # Check if this email has already been seen across all contacts
                                    if email != "NA" and email in artist_seen_emails:
                                        print(f"      Email {email} already seen - marking as duplicate")
                                        email = "DUPLICATE"
                                    elif email != "NA":
                                        artist_seen_emails.add(email)
                                    
                                    # Since no territory info, categorize as UNKNOWN
                                    region = 'Unknown'
                                    
                                    all_agency_contacts.append({
                                        'name': agent_name,
                                        'email': email,
                                        'agency_name': agency_name,
                                        'region': region
                                    })
                                    
                                    # Move mouse away to close any open popup and prevent interference
                                    actions = ActionChains(driver)
                                    actions.move_by_offset(0, -100).perform()
                                    time.sleep(1)  # Brief pause to ensure popup closes
                                except NoSuchElementException:
                                    continue
                    else:
                        # Process each territory
                        for territory_header in territory_headers:
                            territory = territory_header.text.strip()
                            print(f"  Territory: {territory}")
                            
                            # Map territory to our region categories
                            region = map_territory_to_region(territory)
                            
                            # Look for agents in this territory - ensure they are labeled as AGENT
                            # Look for all AGENT titles within the agency section
                            agent_titles = agency_section.find_elements(By.CSS_SELECTOR, "span.personTitle_q_4QkTVs6zmZ")
                            
                            for title_element in agent_titles:
                                if title_element.text.strip() == "AGENT":
                                    # Find the agent name that follows this title
                                    try:
                                        agent_name_element = title_element.find_element(By.XPATH, "following-sibling::a[contains(@class, 'personName_bR1CBq5XvKoS')]")
                                        agent_name = agent_name_element.text.strip()
                                        
                                        # Skip if we've already seen this agent
                                        if agent_name in seen_agents:
                                            continue
                                        
                                        seen_agents.add(agent_name)
                                        print(f"    Agent: {agent_name}")
                                        
                                        # Extract email for this agent
                                        email = extract_agent_email(agent_name_element)
                                        print(f"      Email: {email}")
                                        
                                        # Check if this email has already been seen across all contacts
                                        if email != "NA" and email in artist_seen_emails:
                                            print(f"      Email {email} already seen - marking as duplicate")
                                            email = "DUPLICATE"
                                        elif email != "NA":
                                            artist_seen_emails.add(email)
                                        
                                        all_agency_contacts.append({
                                            'name': agent_name,
                                            'email': email,
                                            'agency_name': agency_name,
                                            'region': region
                                        })
                                        
                                        # Move mouse away to close any open popup and prevent interference
                                        actions = ActionChains(driver)
                                        actions.move_by_offset(0, -100).perform()
                                        time.sleep(1)  # Brief pause to ensure popup closes
                                    except NoSuchElementException:
                                        continue
                            
                except Exception as e:
                    print(f"Error processing agency {agency_name if 'agency_name' in locals() else 'unknown'}: {e}")
                    continue
            
            return all_agency_contacts
            
        except TimeoutException:
            print(f"Agency section not found for {artist_name}")
            return []
            
    except Exception as e:
        print(f"Error processing agency info for {artist_name}: {e}")
        return []

def map_territory_to_region(territory):
    """Map territory text to our region categories"""
    territory_lower = territory.lower()
    
    if 'usa' in territory_lower or 'united states' in territory_lower or 'north america' in territory_lower or 'na' in territory_lower:
        return 'NA'
    elif 'eu' in territory_lower or 'europe' in territory_lower or 'uk' in territory_lower or 'germany' in territory_lower or 'france' in territory_lower:
        return 'OTHER'
    elif 'ww' in territory_lower or 'worldwide' in territory_lower or 'global' in territory_lower:
        return 'OTHER'
    else:
        return 'UNKNOWN'  # Unknown/Other territories

def extract_agent_email(agent_element):
    """Extract email from an agent element by hovering over the message icon"""
    email = "NA"
    try:
        # Find the message icon next to the agent name
        message_icon = agent_element.find_element(By.XPATH, "following-sibling::span[contains(@class, 'anticon-message')]")
        
        # Hover over the message icon to reveal email
        actions = ActionChains(driver)
        actions.move_to_element(message_icon).perform()
        
        # Wait longer for the popup to appear and load
        time.sleep(4)  # Increased from 2 to 4 seconds
        
        # Look for email in the popup
        try:
            # Try to find email in various possible popup locations
            popup_elements = driver.find_elements(By.CSS_SELECTOR, ".ant-popover-content, .ant-popover-inner, [class*='popover']")
            
            for popup in popup_elements:
                popup_text = popup.text.lower()
                if '@' in popup_text:
                    # Extract email from popup text
                    lines = popup_text.split('\n')
                    for line in lines:
                        if '@' in line and '.' in line:
                            email = line.strip()
                            break
                    if email != "NA":
                        break
            
            if email == "NA":
                # Alternative approach: look for email in the page after hover
                email_elements = driver.find_elements(By.XPATH, "//*[contains(text(), '@')]")
                for elem in email_elements:
                    text = elem.text
                    if '@' in text and '.' in text:
                        email = text.strip()
                        break
        
        except Exception as e:
            print(f"Could not extract email from popup: {e}")
            email = "NA"
        
        # Move mouse away to close popup and prevent interference with next hover
        actions.move_by_offset(0, -100).perform()
        time.sleep(1)  # Brief pause to ensure popup closes
        
    except NoSuchElementException:
        print("No message icon found for email")
        email = "NA"
    
    return email

def run_pollstar_scraper():
    """Run Pollstar scraper for artists without contact information"""
    if not POLLSTAR_AVAILABLE:
        print("Pollstar scraper not available. Skipping Pollstar search.")
        return
    
    print("\n" + "="*60)
    print("STARTING POLLSTAR SCRAPER")
    print("="*60)
    print("Searching Pollstar for artists without contact information...")
    print("="*60 + "\n")
    
    try:
        # Initialize Pollstar scraper
        pollstar_scraper = PollstarScraper()
        
        # You'll need to provide actual Pollstar credentials
        username = "your_pollstar_username"  # Replace with actual credentials
        password = "your_pollstar_password"  # Replace with actual credentials
        
        if pollstar_scraper.login_to_pollstar(username, password):
            # Process artists without contacts from ROSTR results
            pollstar_scraper.process_artists_without_contacts('rostr_management_contacts.csv')
        else:
            print("Failed to login to Pollstar. Skipping Pollstar search.")
            
    except Exception as e:
        print(f"Error running Pollstar scraper: {e}")
    finally:
        if 'pollstar_scraper' in locals():
            pollstar_scraper.close()

def main():
    """Main function to process all artists"""
    # Automated login first
    if not automated_login():
        print("Login failed. Exiting script.")
        driver.quit()
        return
    
    print("Login successful! Proceeding with scraping...\n")
    
    # Read artist names from CSV
    artists = []
    try:
        with open('NY DATA TRACKER - Sheet1.csv', 'r', encoding='utf-8') as file:
            reader = csv.DictReader(file)
            for row in reader:
                if row['Artist'].strip():  # Skip empty rows
                    artists.append(row['Artist'].strip())
    except FileNotFoundError:
        print("CSV file not found. Please ensure 'NY DATA TRACKER - Sheet1.csv' is in the same directory.")
        return

    print(f"Found {len(artists)} artists to process")
    
    # Create output CSV with new structure for multiple contacts
    output_file = 'rostr_management_contacts.csv'
    with open(output_file, 'w', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        
        # Create header row with multiple contact columns
        header = ['Artist']
        
        # Add management contact columns (up to 5)
        for i in range(1, 6):
            header.extend([f'Management Contact {i}', f'Management Email {i}'])
        
        # Add agency contact columns (up to 5)
        for i in range(1, 6):
            header.extend([f'Agency Contact {i}', f'Agency Email {i}', f'Agency Region {i}'])
        
        # Add notes column
        header.append('Notes')
        
        writer.writerow(header)
        
        # Process each artist
        for i, artist in enumerate(artists, 1):
            print(f"\nProcessing {i}/{len(artists)}: {artist}")
            
            # Track seen emails across all contacts for this artist to prevent duplication
            artist_seen_emails = set()
            
            # Check management info
            managers = check_management_info(artist, artist_seen_emails)
            
            # Check agency info
            agency_contacts = check_agency_info(artist, artist_seen_emails)
            
            # Prepare row data
            row_data = [artist]
            
            # Add management contacts (up to 5)
            for i in range(5):
                if i < len(managers):
                    manager = managers[i]
                    row_data.extend([
                        f"{manager['name']} ({manager['region']})",
                        manager['email']
                    ])
                else:
                    row_data.extend(['NA', 'NA'])
            
            # Add agency contacts (up to 5)
            for i in range(5):
                if i < len(agency_contacts):
                    contact = agency_contacts[i]
                    row_data.extend([
                        f"{contact['name']} ({contact['region']})",
                        contact['email'],
                        contact['region']
                    ])
                else:
                    row_data.extend(['NA', 'NA', 'NA'])
            
            # Check if any agency is Wasserman for notes
            notes = ""
            if agency_contacts:
                for contact in agency_contacts:
                    if contact and 'agency_name' in contact:
                        if 'wasserman' in contact['agency_name'].lower():
                            notes = "wasserman"
                            break
            
            # Add notes
            row_data.append(notes)
            
            # Write row to CSV
            writer.writerow(row_data)
            
            # Small delay between requests
            time.sleep(2)
    
    print(f"\nROSTR scraping completed! Results saved to {output_file}")
    driver.quit()
    
    # Now run Pollstar scraper for artists without contacts
    print("\n" + "="*60)
    print("ROSTR SCRAPING COMPLETE - STARTING POLLSTAR SCRAPER")
    print("="*60)
    
    run_pollstar_scraper()
    
    print("\n" + "="*60)
    print("ALL SCRAPING COMPLETED!")
    print("="*60)
    print("ROSTR results: rostr_management_contacts.csv")
    print("Pollstar results: pollstar_contacts.csv")
    print("="*60)

if __name__ == "__main__":
    main()