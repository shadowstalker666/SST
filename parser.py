import time
import json
import requests
from bs4 import BeautifulSoup
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.action_chains import ActionChains
from webdriver_manager.chrome import ChromeDriverManager

driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()))
driver.get("https://kitka-sonya.com/shop/")

time.sleep(2)

last_height = driver.execute_script("return document.body.scrollHeight")
while True:
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
    time.sleep(1)
    new_height = driver.execute_script("return document.body.scrollHeight")
    if new_height == last_height:
        break
    last_height = new_height

products_count = len(driver.find_elements(By.CSS_SELECTOR, "li.col-xl-4.col-lg-4.col-md-6.col-6"))
while True:
    try:
        btn = driver.find_element(By.CSS_SELECTOR, "span.loadmore-button-text")
        driver.execute_script("arguments[0].scrollIntoView(true);", btn)
        ActionChains(driver).move_to_element(btn).click().perform()

        timeout = time.time() + 10
        while time.time() < timeout:
            products_new = driver.find_elements(By.CSS_SELECTOR, "li.col-xl-4.col-lg-4.col-md-6.col-6")
            if len(products_new) > products_count:
                products_count = len(products_new)
                break
            time.sleep(0.5)
        else:
            break
        time.sleep(1)
    except:
        break

all_products = []
products = driver.find_elements(By.CSS_SELECTOR, "li.col-xl-4.col-lg-4.col-md-6.col-6")

for p in products:
    try:
        title_elem = p.find_element(By.CSS_SELECTOR, "h3.product-title a")
        title = title_elem.text
        url = title_elem.get_attribute("href")
    except:
        title = ""
        url = ""

    price = ""
    discount_price = ""
    try:
        price = p.find_element(By.CSS_SELECTOR, "ins .woocommerce-Price-amount").text
        try:
            discount_price = p.find_element(By.CSS_SELECTOR, "del .woocommerce-Price-amount").text
        except:
            discount_price = ""
    except:
        try:
            price = p.find_element(By.CSS_SELECTOR, "span.woocommerce-Price-amount.amount").text
        except:
            price = ""

    try:
        rating_elem = p.find_element(By.CSS_SELECTOR, "div.star-rating")
        rating = rating_elem.get_attribute("aria-label")
    except:
        rating = ""

    try:
        img_elem = p.find_element(By.CSS_SELECTOR, "img.wvs-archive-product-image")
        img_url = img_elem.get_attribute("src")
    except:
        img_url = ""

    additional_info = {}
    if url:
        try:
            html = requests.get(url).text
            soup = BeautifulSoup(html, "lxml")
            rows = soup.select('#tab-additional_information table.woocommerce-product-attributes tr')
            for row in rows:
                key = row.select_one('th').get_text(strip=True)
                value = row.select_one('td').get_text(" ", strip=True)
                additional_info[key] = value
        except:
            additional_info = {}

    product_data = {
        "title": title,
        "price": price,
        "discount_price": discount_price,
        "rating": rating,
        "url": url,
        "image": img_url,
        "additional_info": additional_info
    }
    all_products.append(product_data)

with open("products.json", "w", encoding="utf-8") as f:
    json.dump(all_products, f, ensure_ascii=False, indent=4)

driver.quit()
print(f"Парсинг завершён. Всего товаров: {len(all_products)}")
