"""生成演示截图素材：运行真实 CLI，把输出（含反思循环）渲染成终端风格 HTML。"""

import html
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).parent.parent
TOPIC = sys.argv[1] if len(sys.argv) > 1 else "什么是 RAG 检索增强生成"


def run_cli() -> str:
    env = os.environ.copy()
    env["PYTHONIOENCODING"] = "utf-8"
    r = subprocess.run(
        [sys.executable, "main.py", TOPIC],
        cwd=ROOT,
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=240,
    )
    return r.stdout


def esc(s: str) -> str:
    return html.escape(s).replace("\n", "\n")


output = run_cli()
lines = output.split("\n")
shown = "\n".join(lines[:45]) + ("\n…（完整报告见运行输出）" if len(lines) > 45 else "")

html_doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
*{{box-sizing:border-box;margin:0;padding:0}}
body{{background:#11111b;color:#cdd6f4;font-family:"Cascadia Code","Consolas","Courier New",monospace;font-size:13px;line-height:1.55;width:920px}}
.bar{{display:flex;align-items:center;gap:8px;background:#181825;padding:10px 14px;border-bottom:1px solid #313244}}
.dot{{width:12px;height:12px;border-radius:50%}}
.title{{margin-left:10px;color:#6c7086;font-size:12px}}
.term{{padding:16px 18px}}
.cmd-line{{margin-bottom:12px}}
.prompt{{color:#a6e3a1;font-weight:700}}
.cmd{{color:#f9e2af}}
pre{{white-space:pre-wrap;word-break:break-word;font-family:inherit}}
</style>
</head>
<body>
<div class="bar">
  <span class="dot" style="background:#f38ba8"></span>
  <span class="dot" style="background:#fab387"></span>
  <span class="dot" style="background:#a6e3a1"></span>
  <span class="title">LangGraph 多智能体研究团队 · 反思循环</span>
</div>
<div class="term">
  <div class="cmd-line"><span class="prompt">$</span> <span class="cmd">python main.py "{esc(TOPIC)}"</span></div>
  <pre>{esc(shown)}</pre>
</div>
</body>
</html>"""

(ROOT / "assets").mkdir(exist_ok=True)
(ROOT / "assets" / "demo.html").write_text(html_doc, encoding="utf-8")
print("已生成 assets/demo.html")
