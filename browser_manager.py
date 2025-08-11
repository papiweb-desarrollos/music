import asyncio
import time
import logging
from typing import Optional, Dict, Any, List
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
from playwright.async_api import async_playwright, Browser, Page
from fake_useragent import UserAgent
from config import Config

class BrowserManager:
    """Manages browser instances for web scraping and AI service interaction"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.selenium_drivers: Dict[str, webdriver.Chrome] = {}
        self.playwright_browsers: Dict[str, Browser] = {}
        self.playwright_pages: Dict[str, Page] = {}
        self.ua = UserAgent()
        
    async def init_playwright(self):
        """Initialize Playwright browser instances"""
        try:
            self.playwright = await async_playwright().start()
            
            for service_name in Config.AI_SERVICES.keys():
                if Config.is_service_enabled(service_name):
                    browser = await self.playwright.chromium.launch(
                        headless=Config.BROWSER_HEADLESS,
                        args=[
                            '--no-sandbox',
                            '--disable-dev-shm-usage',
                            '--disable-blink-features=AutomationControlled',
                            '--disable-web-security',
                            '--disable-features=VizDisplayCompositor'
                        ]
                    )
                    
                    context = await browser.new_context(
                        user_agent=self.ua.random,
                        viewport={'width': 1920, 'height': 1080}
                    )
                    
                    page = await context.new_page()
                    
                    # Set extra headers to avoid detection
                    await page.set_extra_http_headers({
                        'Accept-Language': 'en-US,en;q=0.9',
                        'Accept-Encoding': 'gzip, deflate, br',
                        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'
                    })
                    
                    self.playwright_browsers[service_name] = browser
                    self.playwright_pages[service_name] = page
                    
                    self.logger.info(f"Initialized Playwright browser for {service_name}")
                    
        except Exception as e:
            self.logger.error(f"Failed to initialize Playwright: {e}")
            raise
    
    def init_selenium(self):
        """Initialize Selenium WebDriver instances"""
        try:
            for service_name in Config.AI_SERVICES.keys():
                if Config.is_service_enabled(service_name):
                    options = Options()
                    
                    if Config.BROWSER_HEADLESS:
                        options.add_argument('--headless')
                    
                    options.add_argument('--no-sandbox')
                    options.add_argument('--disable-dev-shm-usage')
                    options.add_argument('--disable-blink-features=AutomationControlled')
                    options.add_argument('--disable-web-security')
                    options.add_argument(f'--user-agent={self.ua.random}')
                    options.add_argument('--window-size=1920,1080')
                    
                    # Add experimental options to avoid detection
                    options.add_experimental_option("excludeSwitches", ["enable-automation"])
                    options.add_experimental_option('useAutomationExtension', False)
                    
                    driver = webdriver.Chrome(options=options)
                    
                    # Execute script to avoid detection
                    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
                    
                    self.selenium_drivers[service_name] = driver
                    self.logger.info(f"Initialized Selenium WebDriver for {service_name}")
                    
        except Exception as e:
            self.logger.error(f"Failed to initialize Selenium: {e}")
            raise
    
    async def navigate_to_service(self, service_name: str, url: str = None) -> bool:
        """Navigate to a specific AI service"""
        try:
            service_config = Config.get_ai_service_config(service_name)
            target_url = url or service_config.get("url")
            
            if not target_url:
                self.logger.error(f"No URL configured for service: {service_name}")
                return False
            
            # Try Playwright first
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                await page.goto(target_url, wait_until='networkidle')
                await asyncio.sleep(Config.SCRAPING_DELAY)
                self.logger.info(f"Navigated to {target_url} using Playwright")
                return True
            
            # Fallback to Selenium
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                driver.get(target_url)
                time.sleep(Config.SCRAPING_DELAY)
                self.logger.info(f"Navigated to {target_url} using Selenium")
                return True
            
            else:
                self.logger.error(f"No browser instance found for service: {service_name}")
                return False
                
        except Exception as e:
            self.logger.error(f"Failed to navigate to {service_name}: {e}")
            return False
    
    async def wait_for_element(self, service_name: str, selector: str, timeout: int = None) -> bool:
        """Wait for an element to appear on the page"""
        try:
            timeout = timeout or Config.BROWSER_TIMEOUT
            
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                await page.wait_for_selector(selector, timeout=timeout)
                return True
            
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                WebDriverWait(driver, timeout / 1000).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                )
                return True
            
            return False
            
        except TimeoutException:
            self.logger.warning(f"Timeout waiting for element: {selector}")
            return False
        except Exception as e:
            self.logger.error(f"Error waiting for element: {e}")
            return False
    
    async def click_element(self, service_name: str, selector: str) -> bool:
        """Click on an element"""
        try:
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                await page.click(selector)
                return True
            
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                element = driver.find_element(By.CSS_SELECTOR, selector)
                element.click()
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to click element {selector}: {e}")
            return False
    
    async def type_text(self, service_name: str, selector: str, text: str) -> bool:
        """Type text into an input field"""
        try:
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                await page.fill(selector, text)
                return True
            
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                element = driver.find_element(By.CSS_SELECTOR, selector)
                element.clear()
                element.send_keys(text)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to type text in {selector}: {e}")
            return False
    
    async def get_page_content(self, service_name: str) -> str:
        """Get the current page content"""
        try:
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                return await page.content()
            
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                return driver.page_source
            
            return ""
            
        except Exception as e:
            self.logger.error(f"Failed to get page content: {e}")
            return ""
    
    async def take_screenshot(self, service_name: str, filename: str) -> bool:
        """Take a screenshot of the current page"""
        try:
            if service_name in self.playwright_pages:
                page = self.playwright_pages[service_name]
                await page.screenshot(path=filename)
                return True
            
            elif service_name in self.selenium_drivers:
                driver = self.selenium_drivers[service_name]
                driver.save_screenshot(filename)
                return True
            
            return False
            
        except Exception as e:
            self.logger.error(f"Failed to take screenshot: {e}")
            return False
    
    async def close_all(self):
        """Close all browser instances"""
        try:
            # Close Selenium drivers
            for driver in self.selenium_drivers.values():
                driver.quit()
            self.selenium_drivers.clear()
            
            # Close Playwright browsers
            for browser in self.playwright_browsers.values():
                await browser.close()
            self.playwright_browsers.clear()
            
            self.logger.info("All browser instances closed")
            
        except Exception as e:
            self.logger.error(f"Error closing browsers: {e}")
    
    async def close_playwright(self):
        """Close Playwright instances"""
        try:
            if hasattr(self, 'playwright'):
                await self.playwright.stop()
                self.logger.info("Playwright stopped")
        except Exception as e:
            self.logger.error(f"Error stopping Playwright: {e}")