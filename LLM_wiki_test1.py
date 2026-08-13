import argparse
import asyncio
from langchain_openai import ChatOpenAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

async def wiki_llm(har_name):
    # 1. Configure the browser instance (headless, anti-automation flags)
    browser_config = BrowserConfig(
        headless=False,
        extra_chromium_args=['--disable-blink-features=AutomationControlled']
    )
    
    # 2. Configure the context to retain your HAR recording and User-Agent
    context_config = BrowserContextConfig(
        browser_window_size={"width": 1280, "height": 720},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        record_har_path=har_name
    )
    
    browser = Browser(config=browser_config)

    # 3. Define the LLM
    llm = ChatOpenAI(model="gpt-4o")

    # 4. Replace strict Playwright locators with a natural language task sequence
    task = """
    1. Go to https://en.wikipedia.org/wiki/Artificial_intelligence
    2. Read the page and click the link for "computational systems"
    3. On the new page, find and click the link for "machine"
    4. On the new page, find and click the link for "thermodynamic system"
    5. Once that page loads, you are done.
    """

    # 5. Initialize and run the Agent
    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
    )

    print(f"Starting AI Agent. Recording HAR to: {har_name}")
    
    # The agent manages the context internally, applying your context_config
    result = await agent.run()
    
    print("\n--- Navigation Complete ---")
    print(result)

    # Clean up the browser instance to finalize the HAR file
    await browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_name', required=True, help="Path to save the HAR file")
    args = parser.parse_args()
    
    # Run the async function
    asyncio.run(wiki_llm(args.output_name))