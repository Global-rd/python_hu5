
import time
import os
import csv
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
from selenium.common.exceptions import NoSuchElementException

#  Böngésző beállítása (opcionális: headless mód, hogy ne ugorjon fel az ablak)
chrome_options = Options()
# chrome_options.add_argument("--headless") 

driver = webdriver.Chrome(options=chrome_options)

try:
    #  Főoldal megnyitása
    base_url = "https://quotes.toscrape.com/"
    driver.get(base_url)

    # A jobb oldali "Top Ten tags" dobozból kinyerjük a tag-ek neveit
    tag_elements = driver.find_elements(By.CSS_SELECTOR, ".tags-box .tag-item a.tag")
    top_tags = [tag.text.strip() for tag in tag_elements]

    print(f"Top 10 tags: {top_tags}")

    scraped_data = []

    #  Végigmegyünk az egyes tag-eken és a hozzájuk tartozó oldalakon 
    for tag in top_tags:
        print(f"'{tag}' scraping in progress ...")
        # Közvetlenül a tag URL-jére navigálunk
        driver.get(f"{base_url}tag/{tag}/")

        while True:
            # Az aktuális oldalon található összes idézet  megkeresése
            quotes = driver.find_elements(By.CLASS_NAME, "quote")

            for q in quotes:
                text = q.find_element(By.CLASS_NAME, "text").text
                author = q.find_element(By.CLASS_NAME, "author").text

                scraped_data.append({
                    "tag": tag,       # Az eredeti tag  top 10-ből
                    "author": author, # szerző
                    "quote": text     # Idézet
                })

            # Pagination kezelése: megkeressük a "Next" gombot
            try:
                next_button = driver.find_element(By.CSS_SELECTOR, "li.next a")
                next_button.click()
                # Rövid várakozás az oldal betöltésére 
                time.sleep(1.5)
            except NoSuchElementException:
                # Ha nincs több Next  ez az utolsó oldal
                break

    # mentés CSV fájlba
    df = pd.DataFrame(scraped_data)
    output_filename = "top_10_tags_quotes.csv"
    print(f"\nThe '{output_filename}' file is being prepared.")
    # utf-8-sig kódolás
    df.to_csv(output_filename, index=False, encoding="utf-8-sig")
    
    print(f"\nFinished.")

finally:
    # Böngésző bezárása 
    driver.quit()