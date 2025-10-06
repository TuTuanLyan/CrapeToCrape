import time
import requests
from bs4 import BeautifulSoup
import pandas as pd
import json
from urllib.parse import urljoin

BASE_URL = "http://books.toscrape.com/"
CATALOGUE_PAGE = urljoin(BASE_URL, "catalogue/page-{}.html")
HEADERS = {
    "User-Agent": "HomeworkScraper/1.0 (https://github.com/TuTuanLyan/CrapeToCrape) - contact: nguyentuanhtuan313@gmail.com"
}
DELAY = 1.0

def parse_book_card(card, base_url=BASE_URL):
    title_tag = card.h3.a
    title = title_tag["title"].strip()
    rel_url = title_tag["href"]
    product_url = urljoin(base_url + "catalogue/", rel_url.replace("../../", ""))
    price = card.select_one(".price_color").text.strip()
    availability = card.select_one(".availability").text.strip()
    rating_classes = card.select_one(".star-rating")["class"]
    rating = next((r for r in rating_classes if r != "star-rating"), "Unknown")
    return {
        "title": title,
        "price": price,
        "availability": availability,
        "rating": rating,
        "product_url": product_url
    }

def scrape_until_n(n=100):
    results = []
    page = 1
    while len(results) < n:
        page_url = CATALOGUE_PAGE.format(page)
        print(f"[+] Fetching page {page}: {page_url}")
        resp = requests.get(page_url, headers=HEADERS, timeout=15)
        if resp.status_code == 404:
            print("[!] Reached 404 — no more pages.")
            break
        resp.raise_for_status()
        soup = BeautifulSoup(resp.text, "lxml")
        cards = soup.select("article.product_pod")
        if not cards:
            print("[!] No items found on page, stopping.")
            break
        for c in cards:
            if len(results) >= n:
                break
            data = parse_book_card(c, base_url=BASE_URL)
            results.append(data)
        page += 1
        time.sleep(DELAY)
    return results

def save_results(results, json_path="books.json", csv_path="books.csv"):
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    df = pd.DataFrame(results)
    df.to_csv(csv_path, index=False)
    print(f"[+] Saved {len(results)} items into {json_path} and {csv_path}")



def main():
    TARGET = 100
    items = scrape_until_n(TARGET)
    print(f"[+] Collected {len(items)} items.")
    save_results(items)
    pd.read_csv('books.csv')







if __name__ == "__main__":
    main()