from scrapers.amazon import scrape_amazon_hp
from scrapers.canada_computers import scrape_canada_computers_hp
from database import collection
from datetime import datetime

def main():
    print("Debut du scraping...")

    amazon = scrape_amazon_hp()
    canada = scrape_canada_computers_hp(max_products=20)

    all_products = amazon + canada

    for product in all_products:
        product["scrape_date"] = datetime.utcnow().isoformat()

    deleted = collection.delete_many({})
    print(f"{deleted.deleted_count} anciens produits supprimes")

    if all_products:
        collection.insert_many(all_products)
        print(f"{len(all_products)} nouveaux produits sauvegardes")
    else:
        print("Aucun produit a sauvegarder")

if __name__ == "__main__":
    main()