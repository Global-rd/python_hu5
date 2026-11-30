import os
import time
import pandas as pd
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.chrome.options import Options
# Mérkőzések menetrendjét tartalmazó oldalt nem csak egyes mérkőzések oldalait sikerült csak scrappelni
chrome_options = Options()
chrome_options.add_argument("--no-sandbox")
chrome_options.add_argument("--disable-dev-shm-usage")
chrome_options.add_argument("--window-size=1920,1080")
chrome_options.add_argument("--disable-blink-features=AutomationControlled")
chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])

driver = webdriver.Chrome(options=chrome_options)

try:
    url = "https://www.jegkorongszovetseg.hu/event/game/88537"
    print("Oldal megnyitása...")
    driver.get(url)

    #  Cookie ablak bezárása
    time.sleep(5)
    try:
        cookie_btn = driver.find_element(By.XPATH, "//button[contains(., 'Elfogad') or contains(., 'Rendben')]")
        cookie_btn.click()
    except Exception:
        pass

    #  Várakozás, amíg a külső widget és a Shadow DOM betölti az adatokat
    print("Várakozás a táblázat betöltésére (10 mp)...")
    time.sleep(10)

    #  JavaScript függvény, ami a teljes oldalt ÉS minden Shadow DOM-ot átkutat a <table> elemek után
    js_extract_tables = """
    function getAllTables(root) {
        let tables = Array.from(root.querySelectorAll('table'));
        let allElements = root.querySelectorAll('*');
        for (let el of allElements) {
            if (el.shadowRoot) {
                tables = tables.concat(getAllTables(el.shadowRoot));
            }
        }
        return tables;
    }

    let tables = getAllTables(document);
    return tables.map(table => {
        let rows = Array.from(table.querySelectorAll('tr'));
        return rows.map(row => {
            let cells = Array.from(row.querySelectorAll('th, td'));
            return cells.map(c => c.innerText.trim());
        });
    });
    """

    all_tables_data = driver.execute_script(js_extract_tables)
    print(f"Megtalált táblázatok száma (Shadow DOM-mal együtt): {len(all_tables_data)}")

    scraped_data = []

    if len(all_tables_data) > 0:
        # Az első táblázat  sorainak feldolgozása
        first_table = all_tables_data
        print("Fejléc sor:", first_table if first_table else "Üres")

       

    #  Mentés a felhasználó Documents mappájába
    if scraped_data:
        documents_dir = os.path.join(os.path.expanduser("~"), "Documents")
        output_file = os.path.join(documents_dir, "games_88537.csv")

        df = pd.DataFrame(scraped_data)
        df.to_csv(output_file, index=False, encoding="utf-8-sig")

        print(f"\nSIKER! {len(df)} mérkőzés elmentve ide: {output_file}")
        print(df.head())
    else:
        print("\nShadow DOM-ban sem találtam táblázatot. Betöltött elemeket ellenőrzése:")
        # Kiírjuk, milyen egyedi tagek keresése
        tags = driver.execute_script("return [...new Set(Array.from(document.querySelectorAll('*')).map(e => e.tagName.toLowerCase()).filter(t => t.includes('-')))]")
        print("Egyedi komponensek az oldalon:", tags)

except Exception as e:
    print(f"\nHIBA TÖRTÉNT: {type(e).__name__} - {e}")

finally:
    driver.quit()