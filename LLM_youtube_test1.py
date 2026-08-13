import argparse
import asyncio
from langchain_openai import ChatOpenAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

async def yt_llm(har_name):
    # 1. Configure browser to avoid bot detection
    browser_config = BrowserConfig(
        headless=False,
        extra_chromium_args=[
            '--disable-blink-features=AutomationControlled'
        ]
    )
    
    # 2. Configure context to retain your HAR recording and User-Agent
    context_config = BrowserContextConfig(
        browser_window_size={"width": 1280, "height": 720},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        record_har_path=har_name
    )
    
    browser = Browser(config=browser_config)
    llm = ChatOpenAI(model="gpt-4o")

    # --- PHASE 1: SETUP ---
    setup_task = """
    1. Navigate to https://www.youtube.com/watch?v=7bOptq-NPJQ
    2. If a Google/YouTube cookie consent banner appears, dismiss it (Accept or Reject).
    3. Hover over the video player to reveal the bottom control bar.
    4. Click the Settings gear icon, click "Quality", and select "1080p".
    5. Ensure the video is playing (if paused, click Play).
    6. Once the video is playing in 1080p, stop execution.
    """

    print(f"Starting Setup Agent. Recording HAR to: {har_name}")
    setup_agent = Agent(task=setup_task, llm=llm, browser=browser)
    await setup_agent.run()
    
    # --- PHASE 2: TIMING ---
    # Python natively handles the strict 31-second wait to capture the HAR traffic
    print("\nVideo is playing. Listening for 31 seconds...")
    await asyncio.sleep(31)

    # --- PHASE 3: EXTRACTION ---
    # We use a second short-lived agent to wake the UI up and extract the text
    # This replaces your bounding box mouse movement and aria-valuetext locator
    extraction_task = """
    1. The YouTube control bar is likely hidden. Hover over the center of the video player to wake it up.
    2. Look at the screen and read the current video timestamp (progress) and the Title of the video.
    3. Return the Title and the timestamp as your final answer.
    """
    
    print("\nStarting Extraction Agent...")
    extraction_agent = Agent(task=extraction_task, llm=llm, browser=browser)
    result = await extraction_agent.run()
    
    print("\n--- Final Extraction Results ---")
    print(result)

    # 6. Clean up
    print("\nClosing browser and saving HAR.")
    await browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_name', required=True, help="Path to save the HAR file")
    args = parser.parse_args()
    
    asyncio.run(yt_llm(args.output_name))