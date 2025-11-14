from selenium import webdriver
import pickle
import time
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager

# This will download and use the correct ChromeDriver version
service = Service(ChromeDriverManager().install())
driver = webdriver.Chrome(service=service)

# Step 2: Open the ROSTR homepage
driver.get('https://www.rostr.cc/home')

# Step 3: Look for login button and click it, or navigate to login page
print("Please log in to ROSTR manually:")
print("1. Look for a 'Log in' or 'Sign In' button on the page")
print("2. Click it and enter your credentials")
print("3. Wait for the page to fully load after login")
print("4. The script will automatically save your cookies after 30 seconds")

# Step 4: Wait for manual login
time.sleep(30)  # Wait for manual login - adjust this time as needed

# Step 5: Save cookies to a file
pickle.dump(driver.get_cookies(), open("cookies.pkl", "wb"))
print("Cookies saved successfully to cookies.pkl")

# Step 6: Close the browser
driver.quit()
print("Browser closed. You can now run the main scraping script.")
