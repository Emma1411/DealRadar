from scrapers.canada_computers import scrape_canada_computers_hp

products = scrape_canada_computers_hp()

print(f"{len(products)} produits trouvés\n")

for p in products:
    print(p)