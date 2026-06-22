from bs4 import BeautifulSoup
import re

with open(r"D:\AI\python_scripts\whatsapp_automated\chat_source.html", "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")

print("Looking for messages...")

# WhatsApp typically wraps the message list in a div with role="application" or inside #main
main = soup.find("div", id="main")
if main:
    print("Found #main")
    # Let's find anything that looks like a message row
    # Often message rows have 'message-in' or 'message-out' in their class, let's search
    msg_rows = main.find_all(lambda tag: tag.name == "div" and tag.get("class") and any("message-in" in c or "message-out" in c for c in tag.get("class")))
    print(f"Found {len(msg_rows)} items with message-in/out class")
    
    if msg_rows:
        for i, row in enumerate(msg_rows[-3:]):
            classes = " ".join(row.get("class", []))
            print(f"Msg {i} classes: {classes}")
            
            # Let's find all spans inside it
            spans = row.find_all("span")
            for span in spans:
                if span.text.strip():
                    print(f"  Span text: {span.text.strip()[:50]} | Class: {span.get('class')} | Dir: {span.get('dir')}")
    else:
        print("No message-in/out classes found. Let's look for role='row'")
        rows = main.find_all("div", role="row")
        print(f"Found {len(rows)} elements with role='row'")
        for i, row in enumerate(rows[-5:]):
            print(f"Row {i} attributes: {row.attrs}")
            # Find the inner message container which might have data-id
            message_container = row.find("div", {"data-id": True})
            if message_container:
                print(f"  Container data-id: {message_container.get('data-id')}")
            for span in row.find_all("span"):
                if span.text.strip():
                    print(f"  Span text: {span.text.strip()[:50]} | Class: {span.get('class')}")
else:
    print("Could not find #main container.")
