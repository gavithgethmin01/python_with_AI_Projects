import os

import time

from google import genai

from playwright.sync_api import sync_playwright



# --- CONFIGURATION ---

API_KEY = "YOUR_API_KEY" 

os.environ["GOOGLE_API_KEY"] = API_KEY

client = genai.Client(api_key=API_KEY)



def get_best_video_index(titles):

    prompt = f"Pick index (0-4) of LATEST Derana News or LIVE. Return ONLY index. Titles: {titles}"

    try:

        response = client.models.generate_content(model="gemini-1.5-flash", contents=prompt)

        result = "".join(filter(str.isdigit, response.text.strip()))

        return int(result) if result else 0

    except: return 0



def skip_ads(page):

    try:

        ad_selectors = [".ytp-ad-skip-button", ".ytp-skip-ad-button", "button.ytp-ad-skip-button-modern"]

        for s in ad_selectors:

            btn = page.locator(s).first

            if btn.is_visible():

                btn.click()

                print("⏩ Ad Skipped!")

    except: pass



def maintenance_task(page):

    """වීඩියෝ එක ප්ලේ වෙන ගමන් නිරන්තරයෙන් කරන චෙකින් (Chat & Pause)"""

    try:

        page.evaluate("""

            // 1. Live Chat එක තිබේ නම් මකා දැමීම

            var chatFrame = document.querySelector('ytd-live-chat-frame');

            var chatElement = document.querySelector('#chat');

            if(chatFrame) chatFrame.remove();

            if(chatElement) chatElement.remove();



            // 2. වීඩියෝ එක Pause වී ඇත්නම් බලෙන්ම Play කිරීම

            var player = document.querySelector('#movie_player');

            if(player && player.getPlayerState() === 2) { // 2 කියන්නේ Paused state එක

                player.playVideo();

            }

        """)

    except: pass



def run_hybrid_bot():

    with sync_playwright() as p:

        brave_path = "/usr/bin/brave-browser"



        context = p.chromium.launch_persistent_context(

            "./brave_user_data",

            executable_path=brave_path,

            headless=False,

            no_viewport=True, 

            args=["--start-maximized", "--disable-blink-features=AutomationControlled"]

        )

        

        page = context.pages[0]



        print("🔍 Derana News සොයනවා...")

        page.goto("https://www.youtube.com/results?search_query=derana+news&sp=CAI%253D")

        page.wait_for_selector("ytd-video-renderer")

        time.sleep(2)



        video_elements = page.locator("ytd-video-renderer #video-title").all()

        titles_list = [el.get_attribute("title") for el in video_elements[:5]]



        best_index = get_best_video_index(titles_list)

        print(f"✅ AI Selection: {titles_list[best_index]}")

        

        video_elements[best_index].click()

        page.wait_for_selector("#movie_player video", timeout=20000)

        time.sleep(4) 



        # --- SMART FULL SCREEN ---

        print("📺 Full screen කරමින් පවතී...")

        page.locator("#movie_player video").focus()

        page.evaluate("document.querySelector('#movie_player').playVideo();")

        page.keyboard.press("f")

        page.keyboard.press("Shift+C") # Chat එක Hide කිරීමට Shortcut එක



        # loop එක ඇතුලේ වැඩ ටික දිගටම වෙනවා

        print("🎬 Watching News... (Safety Mode Active)")

        try:

            while True:

                skip_ads(page)

                maintenance_task(page) # Chat මකනවා + Pause වුණොත් Play කරනවා

                time.sleep(5) 

        except KeyboardInterrupt:

            print("\n🛑 Stopped.")

        finally:

            context.close()



if name == "__main__":

    run_hybrid_bot()
