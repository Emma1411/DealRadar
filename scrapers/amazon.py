from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import random

def scrape_amazon_hp(max_products=20):
    options = webdriver.ChromeOptions()

    # Headless pour ne pas ouvrir de fenetre
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--window-size=1920,1080")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option("useAutomationExtension", False)
    options.add_argument(
        "user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
        "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
    )

    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )

    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")

    items = []

    try:
        driver.get("https://www.amazon.ca")
        time.sleep(random.uniform(2, 3))

        driver.get("https://www.amazon.ca/s?k=hp+laptop&l=en_CA")
        print("Chargement Amazon...")

        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located(
                (By.CSS_SELECTOR, '[data-component-type="s-search-result"]')
            )
        )

        driver.execute_script("window.scrollTo(0, 600);")
        time.sleep(random.uniform(1, 2))

        soup = BeautifulSoup(driver.page_source, "html.parser")

        if "captcha" in driver.page_source.lower():
            print("CAPTCHA Amazon detecte, scraping impossible")
            return []

        cards = soup.select('[data-asin][data-component-type="s-search-result"]')
        print(f"Amazon: {len(cards)} cards trouvees")

        for card in cards:
            if len(items) >= max_products:
                break
            try:
                name_tag = card.select_one("h2 span")
                price_tag = (
                    card.select_one("span.a-price-whole") or
                    card.select_one("span.a-offscreen")
                )
                link_tag = card.select_one("a.a-link-normal[href]")

                if not name_tag or not link_tag:
                    continue

                name = name_tag.get_text(strip=True)
                price = price_tag.get_text(strip=True) if price_tag else "N/A"
                link = "https://www.amazon.ca" + link_tag["href"].split("?")[0]

                if not name or len(name) < 5:
                    continue

                items.append({
                    "site": "Amazon",
                    "name": name,
                    "price": price,
                    "url": link
                })

            except Exception as e:
                print(f"Erreur card: {e}")
                continue

    except Exception as e:
        print(f"Erreur Amazon: {e}")

    finally:
        driver.quit()

    print(f"Amazon: {len(items)} produits trouves")
    return items[:max_products]