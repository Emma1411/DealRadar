import requests
from bs4 import BeautifulSoup

# On refuse uniquement les accessoires connus
MOTS_EXCLUS = [
    "mouse", "souris", "keyboard", "clavier", "monitor", "ecran",
    "screen", "webcam", "headset", "casque", "printer", "imprimante",
    "ink", "toner", "cartridge", "docking", "dock", "hub", "adapter",
    "adaptateur", "bag", "sac", "sleeve", "case", "charger", "chargeur",
    "battery", "batterie", "cable", "stylus", "pen ", "stand", "wireless mouse",
    "wired mouse", "optical mouse"
]

def est_un_ordinateur(name):
    name_lower = name.lower()
    if any(mot in name_lower for mot in MOTS_EXCLUS):
        return False
    return True

def scrape_canada_computers_hp(max_products=20):
    headers = {
        "User-Agent": (
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
            "AppleWebKit/537.36 (KHTML, like Gecko) "
            "Chrome/124.0.0.0 Safari/537.36"
        )
    }

    keywords = ["hp+laptop", "hp+notebook", "hp+elitebook", "hp+probook", "hp+chromebook"]
    items = []
    seen_urls = set()

    for keyword in keywords:
        if len(items) >= max_products:
            break

        page = 1
        while len(items) < max_products:
            url = f"https://www.canadacomputers.com/search/results_details.php?keywords={keyword}&page={page}"
            response = requests.get(url, headers=headers)
            print(f"'{keyword}' | Page {page} | Status: {response.status_code}")

            soup = BeautifulSoup(response.text, "html.parser")
            name_tags = soup.select("a[content*='canadacomputers.com']")
            print(f"   {len(name_tags)} produits sur cette page")

            if not name_tags:
                break

            items_avant = len(items)

            for tag in name_tags:
                if len(items) >= max_products:
                    break
                try:
                    name = tag.get_text(strip=True)
                    link = tag.get("content")

                    if not name or not link or link in seen_urls:
                        continue

                    if not est_un_ordinateur(name):
                        print(f"   Ignore: {name}")
                        continue

                    parent = tag.find_parent()
                    price_tag = None
                    for _ in range(6):
                        if parent is None:
                            break
                        price_tag = parent.select_one("span.price")
                        if price_tag:
                            break
                        parent = parent.find_parent()

                    price = price_tag.get_text(strip=True) if price_tag else "N/A"

                    seen_urls.add(link)
                    items.append({
                        "site": "Canada Computers",
                        "name": name,
                        "price": price,
                        "url": link
                    })

                except Exception as e:
                    print(f"  Erreur: {e}")
                    continue

            if len(items) == items_avant:
                break

            page += 1

    print(f"Canada Computers : {len(items)} produits trouves (max demande: {max_products})")
    return items[:max_products]