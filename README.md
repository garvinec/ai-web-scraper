# AI Web Scraper

A Python-based web scraper that uses AI to extract structured information from websites. This tool leverages the `crawl4ai` library with Gemini AI to intelligently parse and extract information from webpages.

## Features

- **AI-Powered Extraction**: Uses Gemini AI to intelligently extract information from web pages
- **Concurrent Scraping**: Supports multiple URLs with configurable concurrency and rate limiting
- **Structured Output**: Extracts information into well-defined JSON schemas
- **Error Handling**: Robust error handling with detailed logging and failed URL tracking
- **Rate Limiting**: Built-in delays between requests to be respectful to target websites

## Installation

1. **Fork the repository**

   - Go to the repository page on GitHub
   - Click the "Fork" button in the top right corner
   - This creates your own copy of the repository

2. **Clone your forked repository**

   ```bash
   git clone https://github.com/YOUR_USERNAME/ai_web_scraper.git
   cd ai_web_scraper
   ```

3. **Create a virtual environment**

   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

4. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

5. **Install Playwright browsers** (required for web scraping)

   ```bash
   playwright install
   ```

6. **Set up environment variables**
   Create a `.env` file in the project root and add your LLM API key there

## Getting a Gemini API Key

1. Go to [Google AI Studio](https://aistudio.google.com/)
2. Sign in with your Google account
3. Create a new API key
4. Copy the API key and add it to your `.env` file

## Usage

### Basic Setup

1. **Add URLs to scrape**
   Edit `links.txt` and add the URLs you want to scrape, one per line:

   ```
   www.example1.com
   www.example2.com
   ```

2. **Modify the crawler.py file**
   Open `crawler.py` and make the following changes:

   **a) Create your data schema (around line 17):**
   Replace the `ExampleSchema` class with your own Pydantic model that defines the structure of data you want to extract.

   **b) Update the schema field of the LLMExtractionStrategy object (around line 160):**

   ```python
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
   ```

   **c) Update the LLM configuration (around line 150):**

   ```python
   llm_config = LLMConfig(
       # TODO: Pick the LLM you want to use here (or keep it as is since gemini 2.0 flash is free with limit)
       provider="gemini/gemini-2.0-flash",
       # TODO: Create a .env file and add your API key there
       api_token=os.getenv("GEMINI_API_KEY"),
   )
   ```

3. **Customize extraction instructions**
   Edit `instructions.md` to provide specific instructions for the AI on what to extract and how to format the data.

4. **Run the scraper**
   ```bash
   python crawler.py
   ```

### Configuration

The scraper can be configured by modifying the parameters in `crawler.py`:

For more information, visit the [crawl4ai repo](https://github.com/unclecode/crawl4ai).

### Output

The scraper generates a `scraping_results.json` file containing the information scraped from the web pages

## Project Structure

```
ai_web_scraper/
├── crawler.py          # Main scraper script
├── requirements.txt    # Python dependencies
├── instructions.md     # AI extraction instructions
├── links.txt          # URLs to scrape
├── .env               # Environment variables (create this)
├── venv/              # Virtual environment
└── README.md          # This file
```

## Dependencies

- **crawl4ai**: Web crawling and AI extraction framework
- **pydantic**: Data validation and schema definition
- **python-dotenv**: Environment variable management
- **playwright**: Browser automation (installed automatically)

## Disclaimer

This tool is for educational and research purposes. Please respect website terms of service and robots.txt files when scraping. Always implement appropriate rate limiting and be mindful of the target website's resources.
