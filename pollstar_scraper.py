import csv
import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

class PollstarScraper:
    def __init__(self):
        """Initialize the Pollstar scraper"""
        self.service = Service(ChromeDriverManager().install())
        self.driver = webdriver.Chrome(service=self.service)
        self.wait = WebDriverWait(self.driver, 10)
        
    def login_to_pollstar(self, username, password):
        """Login to Pollstar with provided credentials"""
        try:
            print("Logging into Pollstar...")
            self.driver.get("https://www.pollstar.com/login")
            
            # Wait for login form to load
            time.sleep(3)
            
            # Handle cookie consent banner if present
            try:
                cookie_accept_button = self.wait.until(
                    EC.element_to_be_clickable((By.CSS_SELECTOR, "button[class*='accept'], button[class*='Accept']"))
                )
                cookie_accept_button.click()
                print("Cookie consent accepted")
                time.sleep(1)
            except TimeoutException:
                print("No cookie consent banner found or already accepted")
            
            # Fill in email field (already focused, just send keys)
            email_field = self.wait.until(
                EC.presence_of_element_located((By.CSS_SELECTOR, "input[placeholder='Email']"))
            )
            # Don't clear or click - just send keys since field is already focused
            email_field.send_keys(username)
            print("Email entered successfully")
            
            # Wait a moment
            time.sleep(1)
            
            # Fill in password field
            password_field = self.driver.find_element(By.CSS_SELECTOR, "input[placeholder='Password']")
            password_field.clear()
            password_field.send_keys(password)
            print("Password entered successfully")
            
            # Wait a moment
            time.sleep(1)
            
            # Click the Login button using the exact class structure from the HTML
            login_button = self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']")
            login_button.click()
            print("Login button clicked")
            
            # Wait for login to complete and redirect
            time.sleep(5)
            
            # Check if login was successful by looking for elements that indicate we're logged in
            try:
                # Look for elements that indicate successful login
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "[class*='dashboard'], [class*='profile'], [class*='search'], .user-menu, [class*='logged-in']"))
                )
                print("Successfully logged into Pollstar")
                return True
            except TimeoutException:
                print("Login may have failed. Please check credentials or try again.")
                return False
            
        except Exception as e:
            print(f"Error logging into Pollstar: {e}")
            return False
    
    def search_artist(self, artist_name):
        """Search for an artist on Pollstar and extract contact information"""
        try:
            print(f"Searching for artist: {artist_name}")
            
            # Navigate to search page or use search functionality
            search_url = f"https://www.pollstar.com/search?q={artist_name.replace(' ', '+')}"
            self.driver.get(search_url)
            
            # Wait for search results to load
            time.sleep(3)
            
            # Look for artist results
            artist_results = self.driver.find_elements(By.CSS_SELECTOR, ".artist-result, .search-result, [class*='artist']")
            
            if not artist_results:
                print(f"No results found for {artist_name}")
                return None
            
            # Click on the first artist result
            first_result = artist_results[0]
            first_result.click()
            
            # Wait for artist page to load
            time.sleep(3)
            
            # Extract contact information
            contact_info = self.extract_contact_info(artist_name)
            
            return contact_info
            
        except Exception as e:
            print(f"Error searching for {artist_name}: {e}")
            return None
    
    def extract_contact_info(self, artist_name):
        """Extract contact information from the artist's Pollstar page"""
        try:
            contact_info = {
                'artist_name': artist_name,
                'management_contact': 'NA',
                'management_email': 'NA',
                'agency_contact': 'NA',
                'agency_email': 'NA',
                'source': 'Pollstar'
            }
            
            # Look for management information
            try:
                management_section = self.driver.find_element(By.CSS_SELECTOR, "[class*='management'], [class*='manager']")
                management_contact = management_section.find_element(By.CSS_SELECTOR, "[class*='name'], [class*='contact']")
                contact_info['management_contact'] = management_contact.text.strip()
                
                # Look for management email
                try:
                    management_email = management_section.find_element(By.CSS_SELECTOR, "a[href^='mailto:'], [class*='email']")
                    contact_info['management_email'] = management_email.text.strip()
                except NoSuchElementException:
                    pass
                    
            except NoSuchElementException:
                print("  No management information found")
            
            # Look for agency information
            try:
                agency_section = self.driver.find_element(By.CSS_SELECTOR, "[class*='agency'], [class*='agent']")
                agency_contact = agency_section.find_element(By.CSS_SELECTOR, "[class*='name'], [class*='contact']")
                contact_info['agency_contact'] = agency_contact.text.strip()
                
                # Look for agency email
                try:
                    agency_email = agency_section.find_element(By.CSS_SELECTOR, "a[href^='mailto:'], [class*='email']")
                    contact_info['agency_email'] = agency_email.text.strip()
                except NoSuchElementException:
                    pass
                    
            except NoSuchElementException:
                print("  No agency information found")
            
            return contact_info
            
        except Exception as e:
            print(f"Error extracting contact info: {e}")
            return None
    
    def process_artists_without_contacts(self, csv_file_path):
        """Process all artists that have no contact information from ROSTR"""
        try:
            # Read the ROSTR results CSV
            artists_without_contacts = []
            
            with open(csv_file_path, 'r', encoding='utf-8') as file:
                reader = csv.DictReader(file)
                
                for row in reader:
                    artist_name = row['Artist']
                    
                    # Check if this artist has any contact information
                    has_contacts = False
                    
                    # Check management contacts
                    for i in range(1, 6):
                        if row.get(f'Management Contact {i}', 'NA') != 'NA':
                            has_contacts = True
                            break
                    
                    # Check agency contacts
                    for i in range(1, 6):
                        if row.get(f'Agency Contact {i}', 'NA') != 'NA':
                            has_contacts = True
                            break
                    
                    # If no contacts found, add to list for Pollstar search
                    if not has_contacts:
                        artists_without_contacts.append(artist_name)
            
            print(f"Found {len(artists_without_contacts)} artists without contact information")
            
            # Create output CSV for Pollstar results
            output_file = 'pollstar_contacts.csv'
            with open(output_file, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file)
                writer.writerow([
                    'Artist Name',
                    'Management Contact',
                    'Management Email',
                    'Agency Contact',
                    'Agency Email',
                    'Source'
                ])
                
                # Process each artist without contacts
                for i, artist in enumerate(artists_without_contacts, 1):
                    print(f"\nProcessing {i}/{len(artists_without_contacts)}: {artist}")
                    
                    contact_info = self.search_artist(artist)
                    
                    if contact_info:
                        writer.writerow([
                            contact_info['artist_name'],
                            contact_info['management_contact'],
                            contact_info['management_email'],
                            contact_info['agency_contact'],
                            contact_info['agency_email'],
                            contact_info['source']
                        ])
                    else:
                        # Write empty row if no contact info found
                        writer.writerow([artist, 'NA', 'NA', 'NA', 'NA', 'Pollstar'])
                    
                    # Small delay between requests
                    time.sleep(2)
            
            print(f"\nPollstar scraping completed! Results saved to {output_file}")
            
        except Exception as e:
            print(f"Error processing artists without contacts: {e}")
    
    def close(self):
        """Close the browser"""
        self.driver.quit()

def main():
    """Main function to run Pollstar scraping"""
    # Initialize scraper
    scraper = PollstarScraper()
    
    try:
        # Login to Pollstar with actual credentials
        username = "info@ivotedconcerts.org"
        password = "ei6J4M!Xu56MWTL"
        
        if scraper.login_to_pollstar(username, password):
            # Process artists without contacts from ROSTR results
            scraper.process_artists_without_contacts('rostr_management_contacts.csv')
        else:
            print("Failed to login to Pollstar. Exiting.")
            
    except Exception as e:
        print(f"Error in main: {e}")
    finally:
        scraper.close()

if __name__ == "__main__":
    main() 