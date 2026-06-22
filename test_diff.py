from bs4 import BeautifulSoup

with open(r"D:\AI\python_scripts\whatsapp_automated\chat_source.html", "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")
rows = soup.find_all("div", role="row")

print("Checking differences between outgoing and incoming rows...")

for i, row in enumerate(rows[-5:]):
    text_spans = row.find_all("span", class_="selectable-text")
    if not text_spans: continue
    msg_text = text_spans[-1].text[:20]
    
    html_content = str(row)
    
    # Check indicators
    has_tail_out = "tail-out" in html_content
    has_tail_in = "tail-in" in html_content
    has_read = "wds-ic-read" in html_content
    has_delivered = "wds-ic-delivered" in html_content
    has_sent = "wds-ic-sent" in html_content
    has_time = "wds-ic-time" in html_content
    
    # Let's find ANY attribute or class that only exists in outgoing
    # Often outgoing messages have a data-id that is different. Let's print data-id
    container = row.find("div", {"data-id": True})
    data_id = container.get("data-id") if container else "None"
    
    print(f"Row {i}: '{msg_text}' | tail-out:{has_tail_out} tail-in:{has_tail_in} read:{has_read} del:{has_delivered} sent:{has_sent}")
    print(f"   data-id: {data_id}")
    
    # Let's check classes of the direct children of row
    children_classes = []
    for child in row.find_all(recursive=False):
        children_classes.extend(child.get("class", []))
    print(f"   Direct child classes: {children_classes}")
    
    # Let's check classes of the message container (the one with data-id)
    if container:
        print(f"   Container classes: {container.get('class', [])}")

