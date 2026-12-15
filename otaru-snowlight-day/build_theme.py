"""Build the T3 theme and its English demonstration. Run render.py to regenerate the WebP."""
import json
import re
import xml.etree.ElementTree as ET
from urllib.parse import unquote
from PIL import Image
from art import snow_assets
from wicks import ROOT

SLUG = 'otaru-snowlight-day'
PALETTE = {
    "version": 1,
    "name": "小樽初雪・晨光 Otaru Snowlight Day",
    "appearance": "light",
    "canvas": "#f5f7f9",
    "accent": "#365f76",
    "colors": {
        "chrome": "#edf3f7",
        "toolbar": "#f6f8fa",
        "toolbarForeground": "#263c4c",
        "toolbarBorder": "#c9d6de",
        "toolbarControl": "#e4edf2",
        "toolbarControlForeground": "#304959",
        "toolbarControlHover": "#d7e5ed",
        "surface": "#f8f9fa",
        "surfaceRaised": "#fffefa",
        "surfaceOverlay": "#fffefa",
        "text": "#243645",
        "textMuted": "#4c6170",
        "border": "#c5d3dc",
        "input": "#f8fbfd",
        "focus": "#356984",
        "accentForeground": "#ffffff",
        "secondary": "#e6eef4",
        "secondaryForeground": "#364f60",
        "muted": "#edf2f5",
        "mutedForeground": "#50616e",
        "placeholder": "#546879",
        "secondaryLabel": "#50616e",
        "iconMuted": "#506775",
        "accentSurface": "#dceaf0",
        "accentSurfaceForeground": "#214961",
        "messageSurface": "#f7eadc",
        "messageForeground": "#333b41",
        "messageAction": "#e8eef3",
        "messageActionForeground": "#3d5366",
        "messageActionHover": "#d7e5ee",
        "codeBackground": "#edf3f7",
        "codeForeground": "#253e52",
        "searchMatchBackground": "#ffe6b6",
        "searchMatchForeground": "#57381b",
        "searchMatchActiveBackground": "#f2c381",
        "searchMatchActiveForeground": "#3d2913",
        "sidebar": "#edf3f7",
        "sidebarForeground": "#263e50",
        "sidebarMutedForeground": "#4a6175",
        "sidebarControlSurface": "#f8fafb",
        "sidebarRowHover": "#dfeaf2",
        "sidebarRowActive": "#dfebf1",
        "sidebarRowSelected": "#d8e7ed",
        "sidebarBorder": "#c5d5df",
        "terminalBackground": "#f4f7fa",
        "terminalForeground": "#233c52",
        "terminalCursor": "#24596e",
        "terminalSelection": "#c9e0ef",
        "terminalScrollbar": "#c0d0dc",
        "terminalScrollbarHover": "#86a3b9"
    }
}

MOCK = r"""<!doctype html><html class="light" lang="en" data-theme-id="otaru-snowlight-day"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Otaru Snowlight Day</title>
<style>
:root{--theme-background-image:url("../otaru-snowlight-day/otaru-snowlight-day.webp");--chat-content-max-width:46rem;
 --sidebar:#edf3f7;--surface-raised:#fffefa;--s:250px;color:#243645;font:16px 'Segoe UI','Microsoft JhengHei',sans-serif}
*{box-sizing:border-box}
body{margin:0}
[data-slot=sidebar-wrapper]{height:100dvh;display:flex;width:100%}
[data-slot=sidebar]{width:var(--s);flex:none}
[data-slot=sidebar-inner]{height:100%;font-size:14px;padding:0 10px;display:flex;flex-direction:column}
[data-slot=sidebar-inner] ul{padding:0;margin:0;list-style:none}
.line,[data-sidebar-row]{height:36px;display:flex;align-items:center;gap:10px;padding:0 9px;white-space:nowrap;color:#263e50}
.line.top{height:51px;font-weight:600;gap:10px;margin-bottom:4px}
.bottom{margin-top:auto;margin-bottom:8px}
.mt{margin-left:auto}.dim{color:#4a6175;font-size:12px}
svg{width:17px;height:17px;stroke:currentColor;stroke-width:1.55;vertical-align:middle;fill:none;stroke-linejoin:round;stroke-linecap:round}
[data-sidebar-row]{position:relative;overflow:hidden;margin:3px 0;font-size:14px;padding-left:15px;height:39px}
[data-thread-item]{list-style:none}
[data-sidebar-row] i{width:6px;height:6px;border-radius:50%;background:#7187a1;margin-right:3px}
[data-sidebar-row][aria-current] i{background:#97552e}
[data-sidebar-row][aria-current]{background:var(--sidebar)}
[data-slot=project-monogram]{display:grid;place-items:center;font-size:11px;font-weight:600;color:#fff;background:#415975;border-radius:5px;width:18px;height:18px}
main,[data-chat-column],[data-workspace-area=conversation],[data-chat-canvas]{display:flex;min-width:0;min-height:0;flex:1;position:relative;background-color:#f5f7f9}
[data-chat-column],[data-workspace-area=conversation],[data-chat-canvas]{flex-direction:column}
[data-chat-header]{height:48px;flex:none;display:flex;align-items:center;gap:18px;padding:0 20px;font-size:14px;color:#263c4c;background-color:#f5f7f9}
[data-chat-header] b{font-weight:600}
.messages-timeline-scroll{overflow:auto;flex:1;padding:24px 48px;scrollbar-gutter:stable both-edges}
.messages-timeline-scroll>div{max-width:var(--chat-content-max-width);margin:auto;padding-bottom:188px}
[data-timeline-row-kind]{font-size:16px;line-height:1.7;padding-bottom:9px;margin-bottom:16px}
[data-timeline-row-kind=work]{font-size:13px;color:#4c6170;padding-bottom:0}
[data-message-role=user]{display:flex;justify-content:flex-end}
[data-user-message-bubble]{padding:9px 16px;max-width:85%;border-radius:15px 15px 4px 15px}
.chat-markdown{padding:4px 7px 0}
.chat-markdown-codeblock{padding:14px;border:1px solid;border-radius:12px;background-color:#edf3f7;font:14px/1.6 Consolas,monospace;white-space:pre-wrap}
[data-chat-composer-overlay]{position:absolute;pointer-events:none;inset:auto 0 20px;padding:8px 48px 0;z-index:20}
[data-chat-composer-stack],[data-slot=composer-shell],[data-chat-composer-form]{pointer-events:auto;position:relative;width:100%;margin:0 auto;max-width:var(--chat-content-max-width)}
[data-slot=composer-shell]{isolation:isolate;border-radius:16px;container-type:inline-size}
[data-slot=composer-host]{position:relative;border-radius:16px;z-index:10;box-shadow:0 2px 16px #172b4310}
[data-slot=composer-context-strip]{position:relative;display:flex;align-items:center;gap:8px;font-size:12px;line-height:23px;overflow-x:clip;padding:8px 8px 0;background:#f8fbffcc;backdrop-filter:blur(10px);color:#4c6170}
[data-slot=composer-context-strip] svg{width:14px;height:14px}
[data-slot=composer-host]::after{content:"";inset:0;position:absolute;border:1px solid var(--chat-composer-outline);border-radius:inherit;pointer-events:none}
[data-chat-composer-main-surface]{position:relative;z-index:10;padding:1px}
[data-chat-composer-body]{position:relative;padding:16px 16px 9px}
.composer-tiptap{min-height:62px;outline:none;overflow-wrap:anywhere;line-height:1.5}
p{margin:0}
.composer-tiptap p:has(>br:only-child)::before{content:"Ask anything. @ files, $ skills, / commands";color:#546879;font-size:15px;float:left;pointer-events:none}
.controls{display:flex;gap:16px;align-items:center;font-size:13px;color:#4c6170}
button{display:grid;place-items:center;color:#ffffff;background:#365f76;border-radius:50%;border:0;padding:6px}
.chat-markdown p+p{margin-top:14px}
@media (max-width:1080px){:root{--s:204px}.messages-timeline-scroll,[data-chat-composer-overlay]{padding-inline:24px}}
@media (max-width:760px){[data-slot=sidebar]{display:none}.messages-timeline-scroll,[data-chat-composer-overlay]{padding-inline:14px}.controls{gap:10px}.composer-tiptap p:has(>br:only-child)::before{font-size:13px}}
</style><style>__CSS__</style></head>
<body><div data-slot="sidebar-wrapper">
<div data-slot="sidebar"><div data-slot="sidebar-inner">
<div class="line top"><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M9 4v16"/></svg>T3 Code<svg class="mt" viewBox="0 0 24 24"><path d="M13 5H5Q3 5 3 7V19Q3 21 5 21H17Q19 21 19 19V12M11 14L12 10L20 2L23 5L15 13Z"/></svg></div>
<div class="line"><svg viewBox="0 0 24 24"><path d="M4 12h16M12 4v16"/></svg>New thread</div>
<div class="line"><svg viewBox="0 0 24 24"><circle cx="10" cy="10" r="7"/><path d="M15 15L21 21"/></svg>Search</div>
<div class="line dim" style="margin-top:16px">Projects</div>
<div class="line"><span data-slot="project-monogram">W</span>Winter walks <span class="mt">+</span></div>
<ul>
<li data-thread-item="1"><div data-sidebar-row="1" aria-current="page"><i></i>Snowlight Day<span class="mt dim">Now</span></div></li>
<li data-thread-item="2"><div data-sidebar-row="2"><i></i>On the canal<span class="mt dim">1h</span></div></li>
<li data-thread-item="3"><div data-sidebar-row="3"><i></i>Photo notes<span class="mt dim">1d</span></div></li>
</ul>
<div class="line"><span data-slot="project-monogram" style="background:#845b3d">T</span>Travel journal <span class="mt">+</span></div>
<div class="line bottom"><svg viewBox="0 0 24 24"><path d="M4 7h9m4 0h3M4 17h3m4 0h9M17 7a2 2 0 1 0-4 0 2 2 0 0 0 4 0M11 17a2 2 0 1 0-4 0 2 2 0 0 0 4 0"/></svg>Settings</div>
</div></div>
<main><div data-chat-column>
<header data-chat-header><b>Otaru Snowlight Day</b><svg class="mt" viewBox="0 0 24 24"><path d="M4 5l7 7-7 7M12 19h8"/></svg><svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="16" rx="2"/><path d="M15 4v16"/></svg></header>
<div data-workspace-area="conversation">
<div data-chat-canvas><div class="messages-timeline-scroll"><div><div data-timeline-row-kind="message" data-message-role="user"><div data-user-message-bubble>Which way should I walk this morning?</div></div>
<div data-timeline-row-kind="message" data-message-role="assistant"><div class="chat-markdown">
<p>Take the snowy path toward the bridge. The sun is just reaching the tops of the old warehouses.</p>
<p>Look down as you pass the five little candles. In the canal, a ripple turns the red bricks and blue windows into ribbons of color.</p>
<pre class="chat-markdown-codeblock"><code>t3 theme set otaru-snowlight-day</code></pre>
</div></div></div></div></div>
<div data-chat-composer-overlay><div data-chat-composer-stack><div data-slot="composer-shell" data-context-row="true"><div data-slot="composer-host"><form data-chat-composer-form><div style="position:relative"><div data-chat-composer-main-surface><div data-chat-composer-surface><div data-chat-composer-body>
<div class="composer-tiptap" aria-hidden="true"><p><br></p></div>
<div class="controls"><svg viewBox="0 0 24 24"><path d="M4 12h16M12 4v16"/></svg><span>Codex ⌄</span><span>High ⌄</span><svg class="mt" viewBox="0 0 24 24"><path d="M19 12l-8 8a5.5 5.5 0 0 1-8-8L13 2a4 4 0 0 1 6 6L9 18a2.2 2.2 0 0 1-3-3l9-9"/></svg><button aria-label="Send" type="button"><svg viewBox="0 0 24 24"><path d="M12 20V4M5 11l7-7 7 7"/></svg></button></div>
</div></div></div></div></form></div>
<div><div style="position:relative;z-index:0"><div data-slot="composer-context-strip"><svg class="mt" viewBox="0 0 24 24"><path d="M4 6l8-3 8 3v6q0 4-8 9-8-5-8-9zM3 3l18 18"/></svg>Full access</div></div></div>
</div></div></div>
</div></div></main></div>
</body></html>"""


def pack_css(css, assets):
    css = re.sub(r"/\*.*?\*/","",css,flags=re.S)
    css = re.sub(r"\s+"," ",css).strip()
    css = re.sub(r"\s*([{},;])\s*",r"\1",css).replace(";}", "}")
    for key,value in assets.items():
        assert "@"+key+"@" in css
        css = css.replace("@"+key+"@",value)
    # Internal SVG paint references are encoded as url(%23...). Standalone
    # CSS resources must all be our own self-contained vector tiles.
    outer = re.sub(r'url\("data:image/svg\+xml,[^"]+"\)', 'none', css)
    assert not re.search(r'@[A-Z]+@|@import|image-set\(|\bsrc\(|url\(',outer)
    assert all('url(' not in re.sub(r'url\(#[a-z]+\)', '', value.split(',', 1)[1].replace('%23', '#'))
               for value in assets.values())
    assert len(css.encode('utf-16-le')) // 2 <= 100_000
    return css


def main():
    bg = ROOT / (SLUG + '.webp')
    assert bg.stat().st_size <= 16_000_000
    with Image.open(bg) as animation:
        assert animation.size == (1536,1536) and animation.n_frames == 250
        assert animation.info['loop'] == 0
    css = pack_css((ROOT/'winter.css').read_text(encoding='utf-8'), snow_assets())
    for uri in re.findall(r'url\("data:image/svg\+xml,([^"]+)"\)', css):
        ET.fromstring(unquote(uri))
    theme = dict(PALETTE, css=css)
    (ROOT/'theme.json').write_bytes(json.dumps(theme, ensure_ascii=False, indent=2).encode('utf-8'))
    (ROOT/'mock.html').write_text(MOCK.replace('__CSS__',css), encoding='utf-8')
    print(f"CSS: {len(css):,} / 100,000 | WebP: {bg.stat().st_size:,} bytes | problems: none")


if __name__ == '__main__':
    main()
