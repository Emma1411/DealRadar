from flask import Flask, render_template, jsonify, request
from database import collection
from scrapers.amazon import scrape_amazon_hp
from scrapers.canada_computers import scrape_canada_computers_hp
from datetime import datetime, timezone
import threading
import time

app = Flask(__name__)

# ── État global du scraping ──
scrape_status = {
    "running": False,
    "step": "idle",
    "amazon_done": 0,
    "canada_done": 0,
    "total": 0,
    "error": None,
    "message": ""
}

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/api/products")
def api_products():
    products = list(collection.find({}, {"_id": 0}))
    return jsonify(products)


@app.route("/api/scrape/status")
def scrape_status_route():
    return jsonify(scrape_status)


def run_scraping(amazon_count: int, canada_count: int):
    global scrape_status
    scrape_status.update({
        "running": True,
        "step": "amazon",
        "error": None,
        "message": "Scraping Amazon en cours..."
    })

    try:
        # ── Amazon ──
        scrape_status["step"] = "amazon"
        amazon_products = scrape_amazon_hp(max_products=amazon_count)
        scrape_status["amazon_done"] = len(amazon_products)
        scrape_status["message"] = f"Amazon : {len(amazon_products)} produits"

        time.sleep(1)

        # ── Canada Computers ──
        scrape_status["step"] = "canada"
        canada_products = scrape_canada_computers_hp(max_products=canada_count)
        scrape_status["canada_done"] = len(canada_products)
        scrape_status["message"] = f"Canada Computers : {len(canada_products)} produits"

        time.sleep(1)

        # ── Sauvegarde ──
        scrape_status["step"] = "saving"
        scrape_status["message"] = "Sauvegarde dans MongoDB..."

        all_products = amazon_products + canada_products

        for p in all_products:
            p["scrape_date"] = datetime.now(timezone.utc).isoformat()

        collection.delete_many({})
        if all_products:
            collection.insert_many(all_products)

        # ── Statut final sans stocker les produits dans le status ──
        scrape_status.update({
            "step": "done",
            "total": len(all_products),
            "message": f"Terminé ! {len(all_products)} produits"
        })

    except Exception as e:
        scrape_status.update({
            "step": "error",
            "error": str(e),
            "message": f"Erreur : {str(e)}"
        })
        print(f"ERREUR : {e}")

    finally:
        scrape_status["running"] = False


@app.route("/api/scrape", methods=["POST"])
def api_scrape():
    global scrape_status

    if scrape_status["running"]:
        return jsonify({"error": "Un scraping est déjà en cours"}), 409

    # ── Récupération des paramètres ──
    if request.is_json:
        data = request.get_json(silent=True) or {}
        amazon_count = int(data.get("amazon", 20))
        canada_count = int(data.get("canada", 20))
    else:
        amazon_count = int(request.args.get("amazon", 20))
        canada_count = int(request.args.get("canada", 20))

    amazon_count = max(1, min(amazon_count, 60))
    canada_count = max(1, min(canada_count, 50))

    # ── Lancement du thread de scraping ──
    thread = threading.Thread(
        target=run_scraping,
        args=(amazon_count, canada_count),
        daemon=True
    )
    thread.start()

    return jsonify({"message": "Scraping lancé en arrière-plan"})


if __name__ == "__main__":
    app.run(debug=True, port=5000, use_reloader=False)