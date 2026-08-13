import argparse
import asyncio
from langchain_openai import ChatOpenAI
from browser_use import Agent
from browser_use.browser.browser import Browser, BrowserConfig
from browser_use.browser.context import BrowserContextConfig

async def play_llm(har_name):
    # 1. Configure the browser instance with anti-automation and cache-disabling flags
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
    # We tell the agent to deal with the popups and start the music.
    task = """
    1. Navigate to https://on.soundcloud.com/rakZPRfwxJ0xotFC24
    2. If a cookie consent banner appears, click "Accept" or "I Accept".
    3. Look for the main 'Play' button for the track. 
    4. If a 'Sign up', 'Log in', or 'Open in App' popup modal appears and blocks the play button, close it.
    5. Click the 'Play' button to start the audio.
    6. Once you have clicked play and the audio has started, you are done. Stop execution.
    """

    agent = Agent(
        task=task,
        llm=llm,
        browser=browser,
    )

    print(f"Starting AI Agent to handle setup. Recording HAR to: {har_name}")
    
    # 4. Run the agent. It will navigate, close modals, and click play.
    result = await agent.run()
    print("\n--- Agent Task Complete. Music should be playing. ---")
    print(result)

    # 5. Let standard Python handle the waiting period.
    # The agent's job was to start the music. Python's job is to keep the browser 
    # open for ~30 seconds so the HAR file captures the streaming network traffic.
    print("\nListening for 30 seconds to capture network traffic...")
    await asyncio.sleep(31)

    # 6. Clean up
    print("Time is up. Closing browser and saving HAR.")
    await browser.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument('--output_name', required=True, help="Path to save the HAR file")
    args = parser.parse_args()
    
    asyncio.run(play_llm(args.output_name))