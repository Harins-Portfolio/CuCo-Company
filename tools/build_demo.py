"""Make the shareable demo page from app/Index.html.

The app file is a full HTML document (what Google Apps Script serves).
The demo page needs only the head contents + body contents, without the
<!DOCTYPE>/<html>/<head>/<body> wrapper. Run from the project root:

    python tools/build_demo.py
"""
import re
from pathlib import Path

root = Path(__file__).resolve().parent.parent
src = (root / "app" / "Index.html").read_text(encoding="utf-8")

head = re.search(r"<head>(.*?)</head>", src, re.S).group(1)
body = re.search(r"<body>(.*?)</body>", src, re.S).group(1)
# the publish skeleton supplies charset + viewport
head = re.sub(r'\s*<meta charset="utf-8">', "", head)
head = re.sub(r'\s*<meta name="viewport"[^>]*>', "", head)

out = root / "demo" / "cuco-office-demo.html"
out.parent.mkdir(exist_ok=True)
out.write_text(head.strip() + "\n" + body.strip() + "\n", encoding="utf-8")
print("wrote", out)
