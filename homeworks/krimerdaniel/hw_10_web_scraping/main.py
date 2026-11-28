from scraper import Scraper
import pprint
import os
import time


def main():

    SCRAPED_DATA_PATH = "homeworks/krimerdaniel/hw_10_web_scraping/scraped_data.csv"
    scraper = Scraper()

    scraper.initialize_webdriver()

    urls, tags = scraper.get_top_ten('https://quotes.toscrape.com')

    data = scraper.scrape_quotes(urls, tags)

    scraper.load_data_to_csv(scraped_data=data, filepath=SCRAPED_DATA_PATH)


if __name__ == "__main__":
    main()