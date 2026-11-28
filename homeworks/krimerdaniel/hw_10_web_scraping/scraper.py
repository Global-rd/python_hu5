import my_selectors
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException
import pandas as pd


class Scraper:

    def initialize_webdriver(self):
        options = Options()
        self.driver = webdriver.Chrome(options=options)


    def get_top_ten(self, url):

        self.driver.get(url)

        tags =[]
        urls =[]
        for i in range (1,11):  #Since the name is "Top Ten tags", it is safe to assume that it always contains 10 tags
            tag = WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable((By.XPATH, f"/html/body/div/div[2]/div[2]/span[{i}]/a")))
            tag_name = tag.text
            tags.append(tag_name)
            tag.click()
            tag_page = self.driver. current_url
            urls.append(tag_page)

            try:
                next_button = self.driver.find_element(by=By.XPATH, value="/html/body/div/div[2]/div[1]/nav/ul/li/a")
                        
                while next_button:
                    WebDriverWait(self.driver, 3).until(EC.element_to_be_clickable(next_button))
                    next_button.click()
                    next_page = self.driver.current_url
                    urls.append(next_page)
                    tags.append(tag_name)
            except:
                continue

        return urls, tags

    
    def get_quotes_author(self, url, tag):

        self.driver.get(url)
        elements = len(self.driver.find_elements(by=By.CLASS_NAME, value="quote"))

        data = []
        for i in range(1, elements+1):
            quote = self.driver.find_element(by=By.XPATH, value=f"/html/body/div/div[2]/div[1]/div[{i}]/span[1]")
            author = self.driver.find_element(by=By.XPATH, value=f"/html/body/div/div[2]/div[1]/div[{i}]/span[2]/small")
            data.append([tag, quote.text, author.text])
        return data


    def scrape_quotes(self, urls, tags):

        scraped_data =[]

        for i in range(0, len(urls)):
            url, tag = urls[i], tags[i]
            print(f"Scraping {url}")
            data = self.get_quotes_author(url, tag)
            scraped_data.extend(data)
    
        return scraped_data


    @staticmethod
    def load_data_to_csv(scraped_data, filepath):
        df = pd.DataFrame(scraped_data)
        df.to_csv(filepath, header=['tag', 'quote', 'author'], index=False)