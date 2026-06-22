from bs4 import BeautifulSoup
import json

with open(r"D:\AI\python_scripts\whatsapp_automated\chat_source.html", "r", encoding="utf-8") as f:
    html = f.read()

soup = BeautifulSoup(html, "html.parser")
rows = soup.find_all("div", role="row")

print("Dumping one incoming and one outgoing row...")
out_row = rows[3] # na bujji na estam (outgoing)
in_row = rows[4] # Hmm (incoming)

with open(r"D:\AI\python_scripts\whatsapp_automated\out_row.html", "w", encoding="utf-8") as f:
    f.write(out_row.prettify())
    
with open(r"D:\AI\python_scripts\whatsapp_automated\in_row.html", "w", encoding="utf-8") as f:
    f.write(in_row.prettify())

print("Saved to out_row.html and in_row.html")
