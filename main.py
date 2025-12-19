import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin
import time
import pandas as pd

staar_url = "https://books.toscrape.com/"
current_url = staar_url

all_items = []

headers = {"User-Agent": "Mozilla/5.0(compatible;portfolio-scrape/1.0)"}

while True:
    try:
        res = requests.get(current_url, headers=headers, timeout=10)
        res.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"通信エラー:{e}")
        break

    soup = BeautifulSoup(res.text, "html.parser")

    items = soup.find_all("article", class_="product_pod")
    for item in items:
        a_tag = item.find("h3").find("a")
        title = a_tag.get("title")
        price_tag = item.find("p", class_="price_color")
        price = price_tag.get_text(strip=True) if price_tag else None
        availability_tag = item.find("p", class_="instock availability")
        availability = (
            availability_tag.get_text(strip=True) if availability_tag else None
        )
        rating_tag = item.find("p", class_="star-rating")
        rating = rating_tag["class"][1]
        href = a_tag.get("href")
        url = urljoin(current_url, href) if href else None

        all_items.append(
            {
                "title": title,
                "price": price,
                "availability": availability,
                "rating": rating,
                "url": url,
            }
        )

    next_tag = soup.find("li", class_="next")
    if next_tag:
        href = next_tag.find("a")["href"]
        next_url = urljoin(current_url, href)
    else:
        break

    current_url = next_url
    time.sleep(1)

df = pd.DataFrame(all_items)

df["price"] = df["price"].replace({"Â£": "", "£": "", ",": ""}, regex=True)
df["price"] = pd.to_numeric(df["price"], errors="coerce")

rating_map = {"One": 1, "Two": 2, "Three": 3, "Four": 4, "Five": 5}
df["rating"] = df["rating"].map(rating_map).astype("Int64")

df.to_csv(
    "output/books.csv",
    index=False,
)
