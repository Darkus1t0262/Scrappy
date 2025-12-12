import requests
from bs4 import BeautifulSoup
import re
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from openpyxl import Workbook
from openpyxl.drawing.image import Image
import os
from scipy.stats import chi2
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time
import json

def scrape_instagram_account(username):
    # Note: Scraping may be against TOS, use responsibly
    url = f"https://www.instagram.com/{username}/"
    options = Options()
    options.add_argument("--headless")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    
    # Load cookies if available
    driver.get("https://www.instagram.com")
    try:
        with open('cookies.json', 'r') as f:
            cookies = json.load(f)
        for cookie in cookies:
            driver.add_cookie(cookie)
    except FileNotFoundError:
        print("No cookies.json found, proceeding without cookies.")
    except Exception as e:
        print(f"Error loading cookies: {e}")
    
    driver.get(url)
    try:
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(3)  # Wait for JS to load
        
        # Extract specific counts using Selenium
        posts = None
        followers = None
        following = None
        spans = driver.find_elements(By.CSS_SELECTOR, "header span")
        for span in spans:
            text = span.text
            if 'publicaciones' in text or 'posts' in text:
                posts = int(text.split()[0].replace(',', ''))
            elif 'seguidores' in text or 'followers' in text:
                followers = int(text.split()[0].replace(',', ''))
            elif 'seguidos' in text or 'following' in text:
                following = int(text.split()[0].replace(',', ''))
        
        print(f"Posts: {posts}, Followers: {followers}, Following: {following}")
        print("Note: Scraping followers and followings now (limited to first 100 each for performance).")
        
        # Scrape followers details
        followers_data = []
        if followers and followers > 0:
            try:
                followers_link = driver.find_element(By.XPATH, "//a[contains(., 'seguidores') or contains(., 'followers')]")
                driver.execute_script("arguments[0].click();", followers_link)
                time.sleep(2)
                # Scroll to load followers
                dialog = driver.find_element(By.CSS_SELECTOR, "div[role='dialog']")
                for _ in range(50):  # More scrolls
                    driver.execute_script("arguments[0].scrollTo(0, arguments[0].scrollHeight)", dialog)
                    time.sleep(0.5)
                # Get usernames
                follower_links = driver.find_elements(By.CSS_SELECTOR, "div[role='dialog'] a[href^='/']")
                print(f"Found {len(follower_links)} follower links")
                usernames = list(set([link.get_attribute('href').split('/')[-2] for link in follower_links if link.get_attribute('href') and link.get_attribute('href').count('/') > 3]))
                print(f"Unique follower usernames: {len(usernames)}")
                usernames = usernames[:100]  # Limit
                for uname in usernames:
                    driver.get(f"https://www.instagram.com/{uname}/")
                    time.sleep(2)
                    name = "Unknown"
                    try:
                        name_elem = driver.find_element(By.CSS_SELECTOR, "header h1")
                        name = name_elem.text
                    except:
                        pass
                    bio = ""
                    try:
                        bio_elems = driver.find_elements(By.CSS_SELECTOR, "header div span")
                        if len(bio_elems) > 1:
                            bio = bio_elems[1].text
                    except:
                        pass
                    account_type = "personal"
                    if driver.find_elements(By.CSS_SELECTOR, "[aria-label*='Verified']"):
                        account_type = "verified"
                    category = "none"
                    f_count = None
                    try:
                        f_elem = driver.find_element(By.CSS_SELECTOR, "header a[href*='followers'] span")
                        f_count = int(f_elem.text.replace(',', ''))
                    except:
                        pass
                    fol_count = None
                    try:
                        fol_elem = driver.find_element(By.CSS_SELECTOR, "header a[href*='following'] span")
                        fol_count = int(fol_elem.text.replace(',', ''))
                    except:
                        pass
                    profile_url = f"https://www.instagram.com/{uname}/"
                    followers_data.append({
                        'name': name,
                        'username': uname,
                        'biography': bio,
                        'account_type': account_type,
                        'category': category,
                        'followers_count': f_count,
                        'following_count': fol_count,
                        'profile_url': profile_url
                    })
            except Exception as e:
                print(f"Error scraping followers details: {e}")
        
        # Go back to main profile
        driver.get(url)
        time.sleep(3)  # Wait for page to load
        
        # Scrape followings details
        followings_data = []
        if following and following > 0:
            try:
                followings_link = driver.find_element(By.XPATH, "//a[contains(., 'seguidos') or contains(., 'following')]")
                driver.execute_script("arguments[0].click();", followings_link)
                time.sleep(2)
                # Scroll to load followings
                dialog = driver.find_element(By.CSS_SELECTOR, "div[role='dialog']")
                for _ in range(100):  # More scrolls
                    driver.execute_script("arguments[0].scrollTo(0, arguments[0].scrollHeight)", dialog)
                    time.sleep(0.5)
                # Get usernames
                following_links = driver.find_elements(By.CSS_SELECTOR, "div[role='dialog'] a[href^='/']")
                print(f"Found {len(following_links)} following links")
                usernames = list(set([link.get_attribute('href').split('/')[-2] for link in following_links if link.get_attribute('href') and link.get_attribute('href').count('/') > 3]))
                print(f"Unique following usernames: {len(usernames)}")
                usernames = usernames[:100]  # Limit
                for uname in usernames:
                    driver.get(f"https://www.instagram.com/{uname}/")
                    time.sleep(2)
                    name = "Unknown"
                    try:
                        name_elem = driver.find_element(By.CSS_SELECTOR, "header h1")
                        name = name_elem.text
                    except:
                        pass
                    bio = ""
                    try:
                        bio_elems = driver.find_elements(By.CSS_SELECTOR, "header div span")
                        if len(bio_elems) > 1:
                            bio = bio_elems[1].text
                    except:
                        pass
                    account_type = "personal"
                    if driver.find_elements(By.CSS_SELECTOR, "[aria-label*='Verified']"):
                        account_type = "verified"
                    category = "none"
                    f_count = None
                    try:
                        f_elem = driver.find_element(By.CSS_SELECTOR, "header a[href*='followers'] span")
                        f_count = int(f_elem.text.replace(',', ''))
                    except:
                        pass
                    fol_count = None
                    try:
                        fol_elem = driver.find_element(By.CSS_SELECTOR, "header a[href*='following'] span")
                        fol_count = int(fol_elem.text.replace(',', ''))
                    except:
                        pass
                    profile_url = f"https://www.instagram.com/{uname}/"
                    followings_data.append({
                        'name': name,
                        'username': uname,
                        'biography': bio,
                        'account_type': account_type,
                        'category': category,
                        'followers_count': f_count,
                        'following_count': fol_count,
                        'profile_url': profile_url
                    })
            except Exception as e:
                print(f"Error scraping followings details: {e}")
        
        soup = BeautifulSoup(driver.page_source, 'html.parser')
        numbers = []
        for text in soup.find_all(string=True):
            nums = re.findall(r'\d+', text)
            numbers.extend([int(n) for n in nums if n != '0'])
        driver.quit()
        return numbers, followers_data, followings_data
    except Exception as e:
        print(f"Error scraping: {e}")
        driver.quit()
        return []

def benford_analysis(numbers):
    if not numbers:
        return None
    leading_digits = [int(str(n)[0]) for n in numbers]
    observed = np.bincount(leading_digits, minlength=10)[1:]  # 1-9
    total = sum(observed)
    observed_freq = observed / total
    expected_freq = [np.log10(1 + 1/d) for d in range(1,10)]
    chi_square = sum((o - e*total)**2 / (e*total) for o, e in zip(observed, expected_freq))
    return {
        'observed': observed_freq,
        'expected': expected_freq,
        'chi_square': chi_square,
        'p_value': 1 - chi2.cdf(chi_square, 8)  # approx
    }

def create_excel(results, followers_data, followings_data, filename='results.xlsx'):
    try:
        wb = Workbook()
        ws = wb.active
        ws.title = "Benford Analysis"
        
        # Data
        ws['A1'] = 'Digit'
        ws['B1'] = 'Observed Frequency'
        ws['C1'] = 'Expected Frequency'
        for i in range(1,10):
            ws[f'A{i+1}'] = i
            ws[f'B{i+1}'] = results['observed'][i-1]
            ws[f'C{i+1}'] = results['expected'][i-1]
        
        # Chart
        fig, ax = plt.subplots()
        digits = list(range(1,10))
        ax.bar(digits, results['observed'], label='Observed')
        ax.plot(digits, results['expected'], 'r-', label='Expected')
        ax.set_xlabel('Leading Digit')
        ax.set_ylabel('Frequency')
        ax.legend()
        plt.savefig('chart.png')
        img = Image('chart.png')
        ws.add_image(img, 'E1')
        
        # Followers sheet
        if followers_data:
            ws2 = wb.create_sheet("Followers")
            ws2['A1'] = 'Name'
            ws2['B1'] = 'Username'
            ws2['C1'] = 'Biography'
            ws2['D1'] = 'Account Type'
            ws2['E1'] = 'Category'
            ws2['F1'] = 'Followers Count'
            ws2['G1'] = 'Following Count'
            ws2['H1'] = 'Profile URL'
            for i, data in enumerate(followers_data, 2):
                ws2[f'A{i}'] = data['name']
                ws2[f'B{i}'] = data['username']
                ws2[f'C{i}'] = data['biography']
                ws2[f'D{i}'] = data['account_type']
                ws2[f'E{i}'] = data['category']
                ws2[f'F{i}'] = data['followers_count']
                ws2[f'G{i}'] = data['following_count']
                ws2[f'H{i}'] = data['profile_url']
        
        # Followings sheet
        if followings_data:
            ws3 = wb.create_sheet("Followings")
            ws3['A1'] = 'Name'
            ws3['B1'] = 'Username'
            ws3['C1'] = 'Biography'
            ws3['D1'] = 'Account Type'
            ws3['E1'] = 'Category'
            ws3['F1'] = 'Followers Count'
            ws3['G1'] = 'Following Count'
            ws3['H1'] = 'Profile URL'
            for i, data in enumerate(followings_data, 2):
                ws3[f'A{i}'] = data['name']
                ws3[f'B{i}'] = data['username']
                ws3[f'C{i}'] = data['biography']
                ws3[f'D{i}'] = data['account_type']
                ws3[f'E{i}'] = data['category']
                ws3[f'F{i}'] = data['followers_count']
                ws3[f'G{i}'] = data['following_count']
                ws3[f'H{i}'] = data['profile_url']
        
        wb.save(filename)
        os.remove('chart.png')
        print(f"Excel saved to {filename}")
    except Exception as e:
        print(f"Error saving Excel: {e}")

if __name__ == "__main__":
    username = input("Enter Instagram username: ")
    numbers, followers_data, followings_data = scrape_instagram_account(username)
    results = benford_analysis(numbers)
    if results:
        print(f"Chi-square: {results['chi_square']:.2f}, P-value: {results['p_value']:.4f}")
        if results['p_value'] > 0.05:
            print("Data follows Benford's law (likely real account)")
        else:
            print("Data does not follow Benford's law (possible fake or manipulated)")
        create_excel(results, followers_data, followings_data)
        print("Analysis complete. Check results.xlsx")
    else:
        print("No data found.")