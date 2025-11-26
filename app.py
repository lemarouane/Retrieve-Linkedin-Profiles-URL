import streamlit as st
import pandas as pd
import undetected_chromedriver as uc
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
import time
import random
from io import BytesIO

st.set_page_config(page_title="LinkedIn Profile URL Scraper", layout="wide")

st.title("🔍 LinkedIn Search URL Profile Scraper")
st.markdown("---")

# Warning message
st.warning("""
⚠️ **Important Notice:**
- This tool automates LinkedIn scraping which may violate LinkedIn's Terms of Service
- Use at your own risk and responsibility
- LinkedIn may restrict or ban your account for automated scraping
- Add delays between requests to avoid detection
""")

class LinkedInURLScraper:
    def __init__(self):
        self.driver = None
        self.wait = None
        
    def setup_driver(self, headless=False, user_data_dir=None):
        options = uc.ChromeOptions()
        options.add_argument("--no-sandbox")
        options.add_argument("--disable-dev-shm-usage")
        options.add_argument("--disable-blink-features=AutomationControlled")
        
        user_agents = [
            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/141.0.0.0 Safari/537.36'
        ]
        ua = random.choice(user_agents)
        options.add_argument(f'--user-agent={ua}')
        
        if user_data_dir:
            options.add_argument(f'--user-data-dir={user_data_dir}')
        
        if headless:
            options.add_argument("--headless=new")
        
        self.driver = uc.Chrome(
            options=options,
            use_subprocess=True,
            version_main=141
        )
        self.wait = WebDriverWait(self.driver, 10)
        
        self.driver.execute_cdp_cmd("Page.addScriptToEvaluateOnNewDocument", {
            "source": """
            Object.defineProperty(navigator, 'webdriver', {get: () => false});
            window.navigator.chrome = { runtime: {}, };
            Object.defineProperty(navigator, 'languages', {get: () => ['en-US','en']});
            Object.defineProperty(navigator, 'plugins', {get: () => [1,2,3,4,5]});
            """
        })
    
    def human_delay(self, min_seconds=2, max_seconds=5):
        time.sleep(random.uniform(min_seconds, max_seconds))
    
    def random_scroll(self):
        scroll_pause = random.uniform(0.5, 1.5)
        num_scrolls = random.randint(2, 4)
        for _ in range(num_scrolls):
            scroll_height = random.randint(300, 800)
            self.driver.execute_script(f"window.scrollBy(0, {scroll_height});")
            time.sleep(scroll_pause)
        if random.random() > 0.7:
            self.driver.execute_script("window.scrollBy(0, -300);")
            time.sleep(scroll_pause)
    
    def human_mouse_behavior(self):
        try:
            actions = ActionChains(self.driver)
            width, height = 800, 600
            for _ in range(random.randint(3, 6)):
                x = random.randint(100, width - 100)
                y = random.randint(100, height - 100)
                actions.move_by_offset(x, y).pause(random.uniform(0.2, 0.8))
                if random.random() > 0.7:
                    actions.click()
                actions.perform()
                actions.reset_actions()
            time.sleep(random.uniform(0.5, 1.5))
        except:
            pass
    
    def login(self, email, password, max_captcha_wait=180):
        for attempt in range(3):
            try:
                self.driver.get('https://www.linkedin.com/login')
                self.human_delay(2, 4)
                
                email_field = self.wait.until(EC.presence_of_element_located((By.ID, "username")))
                for char in email:
                    email_field.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                
                self.human_delay(0.5, 1)
                password_field = self.driver.find_element(By.ID, "password")
                for char in password:
                    password_field.send_keys(char)
                    time.sleep(random.uniform(0.05, 0.15))
                
                self.human_delay(0.5, 1.5)
                self.driver.find_element(By.CSS_SELECTOR, "button[type='submit']").click()
                
                start = time.time()
                while time.time() - start < max_captcha_wait:
                    if "feed" in self.driver.current_url or "/in/" in self.driver.current_url:
                        print("Login successful!")
                        self.human_mouse_behavior()
                        return True, "Login successful!"
                    if any(k in self.driver.page_source.lower() for k in ["captcha", "challenge", "verification"]):
                        print("CAPTCHA detected! Waiting 10s for you to solve...")
                        time.sleep(10)
                        continue
                    time.sleep(2)
                print(f"Login timeout (attempt {attempt+1}/3)")
            except Exception as e:
                print(f"Login error (attempt {attempt+1}/3): {e}")
            time.sleep(10)
        return False, "Login failed after 3 attempts"
    
    def extract_profile_urls_from_search(self, search_url, delay=3):
        try:
            self.driver.get(search_url)
            self.human_delay(2, 4)
            
            # Wait for search results to load
            try:
                self.wait.until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='/in/']"))
                )
            except:
                pass
            
            # Random scroll to load content
            self.random_scroll()
            time.sleep(delay)
            
            # Human-like mouse behavior
            self.human_mouse_behavior()
            
            # Extract profile URLs
            links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/in/']")
            profile_urls = []
            seen = set()
            
            for link in links:
                href = link.get_attribute('href')
                if href and '/in/' in href and '/search' not in href:
                    # Clean URL (remove query parameters)
                    clean_url = href.split('?')[0].rstrip('/')
                    if clean_url not in seen:
                        profile_urls.append(clean_url)
                        seen.add(clean_url)
            
            return profile_urls
        except Exception as e:
            print(f"Error extracting URLs from {search_url}: {e}")
            return []
    
    def close(self):
        if self.driver:
            self.driver.quit()

# Sidebar for credentials
st.sidebar.header("⚙️ Configuration")
email = st.sidebar.text_input("LinkedIn Email", type="default")
password = st.sidebar.text_input("LinkedIn Password", type="password")
delay = st.sidebar.slider("Delay between searches (seconds)", 2, 10, 3)
user_data_dir = st.sidebar.text_input("User Data Dir (optional)", value="", 
                                       help="Chrome profile directory to reuse cookies")

st.sidebar.markdown("---")
st.sidebar.info("💡 Your credentials are only used for login and not stored.")

# Main content
st.header("📤 Upload Excel File")
st.markdown("Your Excel file should have a column named **linkedinSearchURL**")

uploaded_file = st.file_uploader("Choose an Excel file", type=['xlsx', 'xls'])

if uploaded_file is not None:
    try:
        # Read Excel file
        df = pd.read_excel(uploaded_file)
        
        st.success(f"✅ File uploaded successfully! Found {len(df)} search URLs")
        
        with st.expander("📋 Preview Data"):
            st.dataframe(df.head(10))
        
        # Check if column exists
        if 'linkedinSearchURL' not in df.columns:
            st.error("❌ Column 'linkedinSearchURL' not found in the Excel file!")
        else:
            # Start scraping button
            if st.button("🚀 Start Scraping Profile URLs", type="primary"):
                if not email or not password:
                    st.error("❌ Please enter your LinkedIn credentials in the sidebar!")
                else:
                    # Initialize scraper
                    scraper = LinkedInURLScraper()
                    all_profile_urls = []
                    
                    progress_bar = st.progress(0)
                    status_text = st.empty()
                    
                    # Create containers for live results
                    st.markdown("---")
                    st.header("📊 Live Results")
                    
                    # Stats container
                    stats_container = st.container()
                    col1, col2, col3 = stats_container.columns(3)
                    total_metric = col1.empty()
                    search_metric = col2.empty()
                    current_metric = col3.empty()
                    
                    # Live results table
                    st.subheader("🔗 Profile URLs Found")
                    results_table = st.empty()
                    
                    try:
                        # Setup driver
                        status_text.text("🔄 Initializing undetected Chrome browser...")
                        scraper.setup_driver(
                            headless=False,
                            user_data_dir=user_data_dir if user_data_dir else None
                        )
                        
                        # Login to LinkedIn
                        status_text.text("🔐 Logging into LinkedIn...")
                        success, msg = scraper.login(email, password)
                        
                        if not success:
                            st.error(f"❌ {msg}")
                            scraper.close()
                        else:
                            st.success(f"✅ {msg}")
                            
                            # Process each search URL
                            for idx, row in df.iterrows():
                                search_url = str(row['linkedinSearchURL']).strip()
                                
                                status_text.text(f"🔍 Processing URL {idx + 1}/{len(df)}: {search_url[:60]}...")
                                
                                # Extract profile URLs
                                urls_found = scraper.extract_profile_urls_from_search(search_url, delay)
                                
                                # Store and display results as they come
                                for url in urls_found:
                                    all_profile_urls.append({
                                        'Search_URL': search_url,
                                        'Profile_URL': url
                                    })
                                
                                # Update live metrics
                                total_metric.metric("Total Profiles Found", len(all_profile_urls))
                                search_metric.metric("Search URLs Processed", f"{idx + 1}/{len(df)}")
                                current_metric.metric("Profiles This Search", len(urls_found))
                                
                                # Update live results table
                                if all_profile_urls:
                                    results_df = pd.DataFrame(all_profile_urls)
                                    results_table.dataframe(
                                        results_df,
                                        use_container_width=True,
                                        height=400
                                    )
                                
                                status_text.text(f"✅ Found {len(urls_found)} profiles in URL {idx + 1}")
                                
                                # Update progress
                                progress_bar.progress((idx + 1) / len(df))
                                
                                # Human delay between searches
                                if idx < len(df) - 1:
                                    time.sleep(random.uniform(2, 4))
                            
                            # Close browser
                            scraper.close()
                            
                            # Final results section
                            st.markdown("---")
                            st.header("✅ Scraping Complete!")
                            
                            if all_profile_urls:
                                results_df = pd.DataFrame(all_profile_urls)
                                
                                st.success(f"🎉 Successfully extracted {len(results_df)} profile URLs!")
                                
                                # Final statistics
                                col1, col2, col3 = st.columns(3)
                                with col1:
                                    st.metric("Total Profiles", len(results_df))
                                with col2:
                                    st.metric("Search URLs Processed", len(df))
                                with col3:
                                    avg_per_search = len(results_df) / len(df)
                                    st.metric("Avg Profiles/Search", f"{avg_per_search:.1f}")
                                
                                # Download button
                                output = BytesIO()
                                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                                    results_df.to_excel(writer, index=False, sheet_name='Profile URLs')
                                output.seek(0)
                                
                                st.download_button(
                                    label="📥 Download All Results as Excel",
                                    data=output,
                                    file_name="linkedin_profile_urls.xlsx",
                                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                                    type="primary"
                                )
                            else:
                                st.warning("⚠️ No profile URLs found!")
                        
                    except Exception as e:
                        st.error(f"❌ An error occurred: {str(e)}")
                        if scraper.driver:
                            scraper.close()
    
    except Exception as e:
        st.error(f"❌ Error reading Excel file: {str(e)}")

# Footer
st.markdown("---")
st.markdown("""
### 📝 Instructions:
1. **Enter credentials** in the sidebar (email & password)
2. **Upload Excel file** with column `linkedinSearchURL`
3. **Click "Start Scraping"** and watch results appear in real-time!
4. **Download results** as Excel file when complete

### 🔧 Advanced Options:
- **User Data Dir**: Specify a Chrome profile directory to reuse login cookies and avoid repeated logins
- **Delay**: Adjust delay between searches to avoid rate limiting (recommended: 3-5 seconds)

### ⚡ Features:
- ✅ **LIVE RESULTS**: See each profile URL as it's found!
- ✅ **Real-time Stats**: Track progress with live metrics
- ✅ Undetected Chrome driver (bypasses bot detection)
- ✅ Human-like behavior (random scrolling, mouse movements, delays)
- ✅ Auto CAPTCHA handling (pauses for manual solving)
- ✅ Rate limit protection with smart delays

**Note:** The scraping process may take time depending on the number of URLs.
""")