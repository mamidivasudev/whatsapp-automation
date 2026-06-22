from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
import time

options = webdriver.ChromeOptions()

options.add_argument(
    r"--user-data-dir=D:\AI\python_scripts\whatsapp_profile"
)

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

driver.get("https://web.whatsapp.com")

print("WhatsApp loaded...")
print("Watching for new messages...\n")

chat_state = {}

while True:
    try:
        chats = driver.find_elements(
            "xpath",
            '//div[@aria-label="Chat list"]//div[@role="row"]'
        )

        print("\n====================")
        print("Chats Found:", len(chats))
        print("====================")

        for i, chat in enumerate(chats[:10]):
            try:
                print(f"\nCHAT {i+1}")
                print(chat.text)
                print("-------------------")
            except:
                pass

        time.sleep(10)

    except Exception as e:
        print("Error:", e)