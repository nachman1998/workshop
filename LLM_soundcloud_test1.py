import argparse
import asyncio
from langchain_openai import ChatOpenAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

async def play_llm(har_name):
    # 1. Configure the browser with anti-automation and cache-disabling flags
    browser_config = BrowserConfig(
        headless=False,
        extra_chromium_args=[
            '--disable-blink-features=AutomationControlled',
            '--disable-cache', 
            '--disk-cache-size=0'
        ]
    )
    
    # 2. Configure the context to retain your HAR recording and User-Agent
    context_config = BrowserContextConfig(
        browser_window_size={"width": 1280, "height": 720},
        user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/148.0.0.0 Safari/537.36',
        record_har_path=har_name
    )
    
    browser = Browser(config=browser_config)
    llm = ChatOpenAI(model="gpt-4o")

    # 3. Define the goal-oriented task.
    # We instruct the agent to ensure the popups are actually gone before proceeding.
    task = """
    1. Navigate to https://on.soundcloud.com/rakZPRfwxJ0xotFC24
    2. If a cookie consent banner appears, click "Accept" or "I Accept". Ensure the banner disappears; if it doesn't, try clicking it again.
    3. Look for the main 'Play' button for the track. 
    4. If a popup modal appears and blocks the play button, click its close button. If the modal does not disappear, try closing it again.
    5. Once all modals are clear, click the 'Play' button to start the audio.
    6. Once the audio has started playing, you are done. Stop execution.
    """

    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
    )

    print(f"Starting AI Agent to handle setup. Recording HAR to: {har_name}")
    
    # 4. Run the agent. It naturally loops its own steps until the task goals are met.
    result = await agent.run()
    print("\n--- Agent Task Complete. Music should be playing. ---")

    # 5. Handle the strict 31-second wait using Python
    # This completely replaces the need to poll the page every 1 second.
    print("\nListening for 31 seconds to capture network traffic...")
    await asyncio.sleep(31)

    # 6. Clean up
    print("Time is up. Closing browser and saving HAR.")
    await browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_name', required=True, help="Path to save the HAR file")
    args = parser.parse_args()
    
    asyncio.run(play_llm(args.output_name))