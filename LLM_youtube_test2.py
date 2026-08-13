import argparse
import asyncio
from langchain_openai import ChatOpenAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

async def yt_complex_llm(har_name):
    # 1. Configure browser (anti-bot flags)
    browser_config = BrowserConfig(
        headless=False,
        extra_chromium_args=['--disable-blink-features=AutomationControlled']
    )
    
    # 2. Configure context (User-Agent, HAR)
    context_config = BrowserContextConfig(
        browser_window_size={"width": 1280, "height": 720},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        record_har_path=har_name
    )
    
    browser = Browser(config=browser_config)
    llm = ChatOpenAI(model="gpt-4o")

    print(f"Starting browser. Recording HAR to: {har_name}")

    # --- PHASE 1: SIDEBAR NAVIGATION LOOP (10x) ---
    for i in range(10):
        print(f"\n--- Sidebar Loop {i+1}/10 ---")
        sidebar_task = """
        1. Navigate to https://www.youtube.com/
        2. If a cookie consent banner appears, click "Accept All" or "Reject All".
        3. Click the hamburger menu (guide button) in the top left.
        4. In the sidebar menu, click "Shorts".
        5. Click the hamburger menu again to reopen the sidebar.
        6. In the sidebar menu, click "Music".
        7. Stop execution.
        """
        agent = Agent(task=sidebar_task, llm=llm, browser=browser)
        await agent.run()

    # --- PHASE 2: VIDEO RELOAD LOOP (20x) ---
    for i in range(20):
        print(f"\n--- Video Loop {i+1}/20 ---")
        
        # We tell the agent to handle the setup, including skipping ads if present.
        setup_task = """
        1. Navigate directly to https://www.youtube.com/watch?v=7bOptq-NPJQ
        2. Check the video player. If an ad is playing, look for a "Skip Ad" button and click it as soon as it appears. If it is an unskippable ad, wait for the actual video to start.
        3. Once the actual video (not an ad) is playing, hover over the center of the video player to wake up the bottom control bar.
        4. Click the Settings gear icon, click "Quality", and select "1080p".
        5. Ensure the video is playing. If it is paused, click Play.
        6. Stop execution.
        """
        agent = Agent(task=setup_task, llm=llm, browser=browser)
        await agent.run()

        # Handle the strict 31-second wait using Python
        print(f"Video should be playing at 1080p. Listening for 31 seconds...")
        await asyncio.sleep(31)

        # Wake the UI and extract the timestamp and title
        extraction_task = """
        1. Hover over the center of the video player to wake up the control bar.
        2. Look at the screen and read the current video timestamp (progress) and the Title of the video.
        3. Return the Title and the timestamp as your final answer.
        """
        extraction_agent = Agent(task=extraction_task, llm=llm, browser=browser)
        result = await extraction_agent.run()
        print(f"Loop {i+1} Extraction: {result}")
        
        # The loop will naturally restart, which acts as the `page.reload()` in your original script

    # --- CLEANUP ---
    print("\nAll loops complete. Closing browser and saving HAR.")
    await browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_name', required=True, help="Path to save the HAR file")
    args = parser.parse_args()
    
    asyncio.run(yt_complex_llm(args.output_name))