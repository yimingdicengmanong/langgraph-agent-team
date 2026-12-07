"""工具层：web 搜索（Bing，无需 API Key，国内可用）。"""

import html
import re
import urllib.parse
import urllib.request
from typing import Dict, List

UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/120 Safari/537.36"
)


def _strip(s: str) -> str:
    s = re.sub(r"<[^>]+>", "", s)
    s = html.unescape(s)
    return re.sub(r"\s+", " ", s).strip()


def web_search(query: str, max_results: int = 6) -> List[Dict]:
    """Bing 搜索结果抓取，返回 [{title, url, snippet}]。"""
    url = "https://www.bing.com/search?q=" + urllib.parse.quote(query) + "&setlang=zh-hans"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    text = urllib.request.urlopen(req, timeout=30).read().decode("utf-8", "ignore")

    results = []
    for block in text.split('<li class="b_algo"')[1:]:
        end = block.find("</li>")
        li = block if end == -1 else block[:end]
        a = re.search(r'<h2[^>]*>\s*<a[^>]*href="([^"]+)"[^>]*>([\s\S]*?)</a>', li)
        if not a:
            continue
        title = _strip(a.group(2))
        if not title:
            continue
        p = re.search(r"<p[^>]*>([\s\S]*?)</p>", li)
        snippet = _strip(p.group(1)) if p else ""
        results.append({"title": title, "url": a.group(1), "snippet": snippet})
        if len(results) >= max_results:
            break
    return results
