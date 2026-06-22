import os
import sys
import io
import time
import threading
import msvcrt
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager

# Force UTF-8 encoding in the console to avoid errors when printing emojis
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

# Threading Globals
stop_thread = False
seen_msg_ids = None
last_seen_messages_text = []
recently_sent = [] # Tracks messages sent from THIS terminal to avoid double-printing

print("Starting Chrome...")

options = webdriver.ChromeOptions()

# Make the profile path perfectly self-contained relative to the script's folder
script_dir = os.path.dirname(os.path.abspath(__file__))
profile_path = os.path.join(script_dir, "whatsapp_profile")
options.add_argument(f"--user-data-dir={profile_path}")

driver = webdriver.Chrome(
    service=Service(ChromeDriverManager().install()),
    options=options
)

driver.get("https://web.whatsapp.com")

print("Waiting for WhatsApp to load...")

while True:
    try:
        if driver.find_elements(By.XPATH, '//div[@aria-label="Chat list"]'):
            break
    except Exception:
        pass
    time.sleep(1)

print("\nWhatsApp loaded successfully!\n")

def get_chats():
    time.sleep(1)
    chat_rows = driver.find_elements(By.XPATH, '//div[@aria-label="Chat list"]//div[@role="row"]')
    chats = []
    
    for row in chat_rows[:15]:
        try:
            title_span = row.find_element(By.XPATH, './/span[@dir="auto" and @title]')
            name = title_span.get_attribute("title")
            chats.append({"name": name, "element": row})
        except Exception:
            pass
            
    return chats

def open_chat(chat_element):
    chat_element.click()
    
    # Smart wait: WhatsApp takes a moment to fetch and render the full chat history when you click a chat.
    # We wait until we see multiple message rows, or timeout after 5 seconds.
    start_time = time.time()
    while time.time() - start_time < 5:
        rows = driver.find_elements(By.XPATH, '//div[@id="main"]//div[@role="row"]')
        if len(rows) > 3:  # If we see a decent chunk of history, it's loaded!
            break
        time.sleep(0.5)
        
    time.sleep(1) # Give it 1 more second to settle just in case

def get_messages(chat_name):
    rows = driver.find_elements(By.XPATH, '//div[@id="main"]//div[@role="row"]')
    parsed_messages = []
    
    # Process ALL rows to guarantee stable sender state from the top of the loaded DOM
    last_sender = chat_name
    
    for row in rows:
        try:
            html = row.get_attribute("innerHTML")
            
            if "tail-out" in html or "wds-ic-read" in html or "wds-ic-delivered" in html or "wds-ic-sent" in html:
                last_sender = "You"
            elif "tail-in" in html:
                last_sender = chat_name
                
            # Extract unique message ID to prevent duplicates
            msg_container = row.find_elements(By.XPATH, './/div[@data-id]')
            msg_id = msg_container[0].get_attribute("data-id") if msg_container else str(hash(html))
                
            text_elements = row.find_elements(By.XPATH, './/span[contains(@class, "selectable-text")]')
            if text_elements:
                text_content = text_elements[-1].text
                if text_content.strip() and text_content != "Hmm": 
                    parsed_messages.append({"id": msg_id, "text": f"{last_sender}: {text_content}", "raw_text": text_content, "sender": last_sender})
        except Exception:
            pass
            
    # We return all of them, but we will only display the last 15 on initial load
    return parsed_messages

def send_message(text):
    try:
        input_boxes = driver.find_elements(By.XPATH, '//footer//div[@contenteditable="true"]')
        if input_boxes:
            input_box = input_boxes[0]
            input_box.send_keys(text)
            input_box.send_keys(Keys.ENTER)
        else:
            print("Could not find the chat input box!")
    except Exception as e:
        print("Failed to send message:", e)

def message_poller(chat_name):
    global stop_thread, seen_msg_ids, last_seen_messages_text, recently_sent
    while not stop_thread:
        try:
            msgs = get_messages(chat_name)
            if seen_msg_ids is not None:
                new_msgs = []
                for m in msgs:
                    if m["id"] not in seen_msg_ids:
                        # Check if we literally just sent this message from the terminal
                        if m["sender"] == "You" and m["raw_text"] in recently_sent:
                            recently_sent.remove(m["raw_text"]) # Consume it so it doesn't print
                        else:
                            new_msgs.append(m["text"]) # Actually print it
                            
                        seen_msg_ids.add(m["id"])
                        last_seen_messages_text.append(m["text"])
                        
                if new_msgs:
                    sys.stdout.write("\n")
                    for text in new_msgs:
                        sys.stdout.write(f"\r{text}\n")
                    sys.stdout.write("You: ")
                    sys.stdout.flush()
        except Exception:
            pass
        time.sleep(3)

# MAIN INTERACTIVE LOOP
while True:
    print("\n" + "="*40)
    print("              CHAT LIST")
    print("="*40)
    
    chats = get_chats()
    if not chats:
        print("Loading chats...")
        time.sleep(2)
        continue
        
    for i, chat in enumerate(chats):
        print(f"{i+1}. {chat['name']}")
        
    print("\nCommands:")
    print("- Enter a number to open a chat (1, 2, ...)")
    print("- 'r' to refresh chat list")
    print("- 'c' to clear terminal")
    print("- 'q' to quit")
    
    choice = input("\nSelect: ").strip().lower()
    
    if choice == 'q':
        print("Closing...")
        driver.quit()
        sys.exit()
    elif choice == 'r':
        continue
    elif choice == 'c':
        clear_terminal()
        continue
    elif choice.isdigit():
        idx = int(choice) - 1
        if 0 <= idx < len(chats):
            selected_chat = chats[idx]
            clear_terminal()
            print(f"\nOpening chat with {selected_chat['name']}...")
            open_chat(selected_chat['element'])
            
            print("\n" + "-"*40)
            print(f"Chat: {selected_chat['name']}")
            print("-" * 40)
            
            # Initial load
            seen_msg_ids = set()
            last_seen_messages_text = []
            recently_sent = []
            
            initial_msgs = get_messages(selected_chat['name'])
            if not initial_msgs:
                print("(No text messages found)")
            else:
                # Only display the last 15 on initial open
                for m in initial_msgs[-15:]:
                    print(m["text"])
                    
                # But mark ALL loaded messages as seen so they don't pop up again
                for m in initial_msgs:
                    seen_msg_ids.add(m["id"])
                    last_seen_messages_text.append(m["text"])
            
            print("-" * 40)
            print("Commands:")
            print("- Just type any text to send a message")
            print("- Type 'b' to go back")
            print("- Type 'c' to clear terminal")
            print("-" * 40)
            
            # Start background thread
            stop_thread = False
            poll_thread = threading.Thread(target=message_poller, args=(selected_chat['name'],))
            poll_thread.daemon = True
            poll_thread.start()
            
            while True:
                msg_input = input("You: ").strip()
                
                if msg_input.lower() == 'b':
                    stop_thread = True
                    poll_thread.join() # wait for thread to close cleanly
                    clear_terminal()
                    break
                elif msg_input.lower() == 'c':
                    clear_terminal()
                    print("-" * 40)
                    print(f"Chat: {selected_chat['name']}")
                    print("-" * 40)
                    for text in last_seen_messages_text[-15:]:
                        print(text)
                    print("-" * 40)
                elif msg_input:
                    recently_sent.append(msg_input)
                    send_message(msg_input)
        else:
            print("Invalid chat number!")
    else:
        print("Invalid command!")
