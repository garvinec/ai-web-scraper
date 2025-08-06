import os
import json
import asyncio
from typing import Optional, List
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from crawl4ai import (AsyncWebCrawler, BrowserConfig,
                      CrawlerRunConfig, CacheMode, LLMConfig)

from crawl4ai.extraction_strategy import LLMExtractionStrategy

import sys

# TODO: Declare object schema: This is the schema that the LLM will use to extract the data. Aka how the output data will be structured.


class ExampleSchema(BaseModel):
    name: str = Field(
        description="The name of the example")
    description: str = Field(
        description="A description of the example")
    amount: Optional[float] = Field(
        description="The amount of the example", default=None)


# Load instructions from markdown file
def load_instructions():
    """Load the extraction instructions from the markdown file."""
    try:
        with open('instructions.md', 'r', encoding='utf-8') as file:
            return file.read()
    except FileNotFoundError:
        print("Warning: instructions.md not found. Using default instructions.")
        return "Extract information from the webpage."


def load_urls_from_file(file_path: str) -> List[str]:
    """Load URLs from a text file, ignoring comments and empty lines."""
    urls = []
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            for line in file:
                line = line.strip()
                if line and not line.startswith('#'):
                    urls.append(line)
        return urls
    except FileNotFoundError:
        print(f"Warning: {file_path} not found.")
        return []


async def scrape_single_url(crawler: AsyncWebCrawler, url: str, crawl_config: CrawlerRunConfig) -> dict:
    """Scrape a single URL and return the extracted data."""
    try:
        print(f"🔄 Scraping: {url}")

        result = await crawler.arun(
            url=url,
            config=crawl_config,
        )

        if result.success:
            try:
                extracted_data = json.loads(result.extracted_content)

                if isinstance(extracted_data, list):
                    extracted_data = extracted_data[0] if extracted_data else {
                    }

                if isinstance(extracted_data, dict):
                    extracted_data['url'] = url

                print(f"✅ Successfully extracted data from: {url}")
                return extracted_data

            except json.JSONDecodeError as e:
                print(f"❌ Failed to parse JSON from {url}: {e}")
                return {"url": url, "error": f"JSON parse error: {e}"}
        else:
            print(f"❌ Failed to scrape {url}: {result.error_message}")
            return {"url": url, "error": result.error_message}

    except Exception as e:
        print(f"❌ Exception while scraping {url}: {e}")
        return {"url": url, "error": str(e)}


async def scrape_multiple_urls(urls: List[str], max_concurrent: int = 3, delay_between_requests: float = 1.0):
    """Scrape multiple URLs with rate limiting and concurrency control."""
    if not urls:
        print("No URLs to scrape!")
        return

    print(
        f"🚀 Starting to scrape {len(urls)} URLs with max {max_concurrent} concurrent requests")
    print(f"⏱️  Delay between requests: {delay_between_requests} seconds")

    async with AsyncWebCrawler(config=browser_config) as crawler:
        sys.path.append("..")
        semaphore = asyncio.Semaphore(max_concurrent)

        async def scrape_with_semaphore(url: str):
            async with semaphore:
                result = await scrape_single_url(crawler, url, crawl_config)
                await asyncio.sleep(delay_between_requests)
                return result

        tasks = [scrape_with_semaphore(url) for url in urls]

        results = await asyncio.gather(*tasks, return_exceptions=True)

        successful_results = []
        failed_results = []

        for i, result in enumerate(results):
            if isinstance(result, Exception):
                print(f"❌ Exception for URL {urls[i]}: {result}")
                failed_results.append({"url": urls[i], "error": str(result)})
            elif isinstance(result, dict) and result.get("error"):
                failed_results.append(result)
            else:
                successful_results.append(result)

        print(f"\n📊 Scraping Summary:")
        print(f"✅ Successful: {len(successful_results)}")
        print(f"❌ Failed: {len(failed_results)}")

        # Save all results to JSON file
        all_results = {
            "successful": successful_results,
            "failed": failed_results,
            "summary": {
                "total_urls": len(urls),
                "successful": len(successful_results),
                "failed": len(failed_results)
            }
        }

        with open('scraping_results.json', 'w') as f:
            json.dump(all_results, f, indent=2)

        print(f"💾 Results saved to scraping_results.json")


INSTRUCTIONS = load_instructions()

llm_config = LLMConfig(
    # TODO: Pick the LLM you want to use here (or keep it as is since gemini 2.0 flash is free with limit)
    provider="gemini/gemini-2.0-flash",
    # TODO: Create a .env file and add your API key there
    api_token=os.getenv("GEMINI_API_KEY"),
)

llm_strategy = LLMExtractionStrategy(
    llm_config=llm_config,
    # TODO: Add the schemas you declared above here
    schema=[ExampleSchema.model_json_schema()],
    extraction_type="schema",
    instruction=INSTRUCTIONS,
    chunk_token_threshold=None,
    apply_chunking=False,
    overlap_rate=0.0,
    input_format="markdown"
)

crawl_config = CrawlerRunConfig(
    extraction_strategy=llm_strategy,
    cache_mode=CacheMode.BYPASS,
    remove_overlay_elements=True,
    exclude_external_links=True,
)

browser_config = BrowserConfig(
    headless=True,
    verbose=True,
    text_mode=True,
)


async def main():
    # Load URLs from the links.txt file
    urls = load_urls_from_file('links.txt')

    if not urls:
        print("No URLs found in links.txt")
        return

    await scrape_multiple_urls(
        urls=urls,
        max_concurrent=3,
        delay_between_requests=1.0
    )


if __name__ == "__main__":
    asyncio.run(main())
