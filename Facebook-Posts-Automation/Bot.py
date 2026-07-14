from selenium import webdriver
from selenium.webdriver.firefox.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import time
import sqlite3
import json


class FacebookBot:
    def __init__(self, username, password, headless=False):
        self.username = username
        self.password = password
        self.headless = headless
        self.driver = None
        self.options = Options()
        
        if self.headless:
            self.options.add_argument("--headless")
        
        # Additional options for better stability
        self.options.add_argument("--no-sandbox")
        self.options.add_argument("--disable-dev-shm-usage")
        self.options.add_argument("--window-size=1920,1080")
    
    def start_driver(self):
        """Initialize and start the Firefox browser driver"""
        try:
            self.driver = webdriver.Firefox(options=self.options)
            self.driver.maximize_window()
            return True
        except Exception as e:
            print(f"Error starting driver: {e}")
            return False
    
    def login(self):
        """Login to Facebook"""
        if not self.driver:
            return False
        
        try:
            self.driver.get("https://www.facebook.com")
            
            # Wait for login form
            wait = WebDriverWait(self.driver, 30)
            
            # Find email/phone field
            email_field = wait.until(EC.presence_of_element_located((By.ID, "email")))
            email_field.send_keys(self.username)
            
            # Find password field
            password_field = self.driver.find_element(By.ID, "pass")
            password_field.send_keys(self.password)
            
            # Click login button
            login_button = self.driver.find_element(By.NAME, "login")
            login_button.click()
            
            # Wait for login to complete
            time.sleep(5)
            
            # Check if login was successful by looking for homepage elements
            try:
                wait.until(EC.presence_of_element_located((By.ID, "feed_jewel")))
                print("Login successful!")
                return True
            except TimeoutException:
                print("Login may have failed. Checking for error messages...")
                return False
                
        except Exception as e:
            print(f"Error during login: {e}")
            return False
    
    def create_post(self, message=None, media_path=None, target_url=None):
        """Create a post on Facebook"""
        if not self.driver:
            return False
        
        try:
            # Navigate to target URL (group or page)
            if target_url:
                self.driver.get(target_url)
                time.sleep(3)
            else:
                # Post to personal timeline
                self.driver.get("https://www.facebook.com")
                time.sleep(3)
            
            # Find the post creation area
            wait = WebDriverWait(self.driver, 10)
            
            # Try different selectors for post creation box
            try:
                # For groups
                post_box = wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, '[data-testid="create_post_placeholder"]')))
            except TimeoutException:
                try:
                    # Alternative selector
                    post_box = self.driver.find_element(By.CSS_SELECTOR, '[aria-label*="What\'s on your mind"]')
                except NoSuchElementException:
                    print("Could not find post creation box")
                    return False
            
            # Click on post box to expand it
            post_box.click()
            time.sleep(2)
            
            # Enter message if provided
            if message:
                # Find the editable div for post content
                try:
                    content_div = wait.until(EC.presence_of_element_located(
                        (By.CSS_SELECTOR, '[data-testid="autofocus-selectOnArrival"]')))
                    content_div.clear()
                    content_div.send_keys(message)
                except Exception as e:
                    print(f"Error entering message: {e}")
            
            # Add media if provided
            if media_path and media_path.strip():
                try:
                    # Find photo/video button
                    media_button = self.driver.find_element(By.CSS_SELECTOR, '[aria-label*="photo"], [aria-label*="video"]')
                    media_button.click()
                    time.sleep(2)
                    
                    # Upload file
                    file_input = self.driver.find_element(By.CSS_SELECTOR, 'input[type="file"]')
                    file_input.send_keys(media_path)
                    time.sleep(3)  # Wait for upload
                except Exception as e:
                    print(f"Error uploading media: {e}")
            
            # Find and click post button
            try:
                post_button = wait.until(EC.element_to_be_clickable(
                    (By.CSS_SELECTOR, '[aria-label*="Post"], [data-testid*="react-composer-post-button"]')))
                post_button.click()
                time.sleep(3)
                print("Post created successfully!")
                return True
            except TimeoutException:
                print("Could not find post button")
                return False
                
        except Exception as e:
            print(f"Error creating post: {e}")
            return False
    
    def scrape_group_members(self, group_url):
        """Scrape members from a Facebook group"""
        if not self.driver:
            return []
        
        members = []
        
        try:
            # Navigate to group page
            self.driver.get(group_url)
            time.sleep(5)
            
            # Find and click on Members tab
            wait = WebDriverWait(self.driver, 10)
            
            try:
                # Look for members link
                members_link = wait.until(EC.presence_of_element_located(
                    (By.CSS_SELECTOR, 'a[href*="/members"]')))
                members_link.click()
                time.sleep(3)
            except TimeoutException:
                print("Could not find members tab")
                return members
            
            # Scroll through members list
            last_height = self.driver.execute_script("return document.body.scrollHeight")
            
            while len(members) < 100:  # Limit to 100 members for demo
                # Get all member profile links
                member_elements = self.driver.find_elements(By.CSS_SELECTOR, 'a[role="link"][href*="/profile.php"], a[role="link"][href*="/facebook.com"]')
                
                for element in member_elements:
                    href = element.get_attribute('href')
                    name = element.text
                    if href and name and href not in [m['profile'] for m in members]:
                        members.append({
                            'name': name,
                            'profile': href
                        })
                
                # Scroll down
                self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                time.sleep(2)
                
                new_height = self.driver.execute_script("return document.body.scrollHeight")
                if new_height == last_height:
                    break
                last_height = new_height
            
            print(f"Scraped {len(members)} members")
            return members
            
        except Exception as e:
            print(f"Error scraping members: {e}")
            return members
    
    def close(self):
        """Close the browser"""
        if self.driver:
            self.driver.quit()


def get_user_credentials(db_path, user_id):
    """Get user credentials from database"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT username, password FROM users WHERE id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    return result


def get_posts_for_user(db_path, user_id):
    """Get posts for a specific user"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, message, media_path FROM posts WHERE user_id = ?", (user_id,))
    posts = cursor.fetchall()
    conn.close()
    return posts


def get_targets_for_user(db_path, user_id):
    """Get targets for a specific user"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT id, url FROM targets WHERE user_id = ?", (user_id,))
    targets = cursor.fetchall()
    conn.close()
    return targets


def get_tasks_for_user(db_path, user_id):
    """Get tasks for a specific user"""
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT id, name, post_id, target_ids, scheduled_date, scheduled_time 
        FROM tasks 
        WHERE user_id = ?
    """, (user_id,))
    tasks = cursor.fetchall()
    conn.close()
    return tasks


if __name__ == "__main__":
    # Example usage
    DB_PATH = 'facebook_bot.db'
    
    # Get first user
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, username, password FROM users LIMIT 1")
    user = cursor.fetchone()
    conn.close()
    
    if user:
        user_id, username, password = user
        
        # Create bot instance
        bot = FacebookBot(username, password, headless=False)
        
        if bot.start_driver():
            if bot.login():
                # Example: Create a post
                # bot.create_post(message="Hello from bot!", target_url="https://www.facebook.com/groups/123456")
                
                # Example: Scrape group members
                # members = bot.scrape_group_members("https://www.facebook.com/groups/123456")
                # print(f"Found {len(members)} members")
                
                pass
            
            bot.close()
    else:
        print("No users found in database. Please create a user first.")
