#!/usr/bin/env python3
"""Lets the projects viewer play videos (a YouTube link or an .mp4 file) in the
same list as your pictures, without touching anything else in projects.html.

Run from your project folder:   python3 add_video.py
(Run add_captions.py first if you have not already.)
A backup is saved as projects.before-video.html first.
"""
import shutil, sys

PATH = "projects.html"
try:
    src = open(PATH, encoding="utf-8").read()
except FileNotFoundError:
    sys.exit("Could not find projects.html here. Run this from the folder that contains it.")

if "lb-video" in src:
    sys.exit("projects.html already supports videos. Nothing to do.")
if "lb-note" not in src:
    sys.exit("Run add_captions.py first (it adds the caption support this builds on), then run this again.")

s = src
report = []


def swap(name, old, new, required=True):
    global s
    if s.count(old) == 1:
        s = s.replace(old, new)
        report.append(("ok", name))
    else:
        report.append(("MISSED" if required else "skipped", name))


# 1. data: an entry may be  - video: "url-or-path"  (with an optional caption)
swap("picture list (Liquid)",
     '{% for g in gallery %}{% assign gsrc = g.src | default: g %}'
     '<li data-src="{{ gsrc | relative_url }}" data-caption="{{ g.caption | escape }}"></li>{% endfor %}',
     '{% for g in gallery %}'
     '{% if g.video %}{% assign v = g.video %}{% unless v contains "://" %}{% assign v = v | relative_url %}{% endunless %}'
     '<li data-video="{{ v | escape }}" data-caption="{{ g.caption | escape }}"></li>'
     '{% else %}{% assign gsrc = g.src | default: g %}'
     '<li data-src="{{ gsrc | relative_url }}" data-caption="{{ g.caption | escape }}"></li>{% endif %}'
     '{% endfor %}')

# 2. the cover must never be a video entry
swap("cover picture (Liquid)",
     '{% assign cover = p.image | default: gallery.first.src | default: gallery.first %}',
     '{% assign cover = p.image | default: gallery.first.src %}'
     '{% if cover == nil or cover == "" %}{% unless gallery.first.video %}{% assign cover = gallery.first %}{% endunless %}{% endif %}')

# 3. style
swap("video style",
     "    .lb-note {",
     "    .lb-video { width: min(900px, calc(100vw - 150px)); aspect-ratio: 16 / 9; background: #000; }\n"
     "    .lb-video iframe { width: 100%; height: 100%; border: 0; display: block; }\n"
     "    .lb-video video { width: 100%; height: 100%; display: block; background: #000; }\n"
     "    .lb-video a { color: #fff; display: flex; height: 100%; align-items: center; justify-content: center; }\n"
     "    @media (max-width: 700px) { .lb-video { width: calc(100vw - 110px); } }\n"
     "    .lb-note {")

# 4. element
swap("video element",
     '<div class="lb-ph" id="lb-ph" hidden>Picture coming soon</div>',
     '<div class="lb-ph" id="lb-ph" hidden>Picture coming soon</div><div class="lb-video" id="lb-video" hidden></div>')

# 5. script
swap("video player code",
     "var pics = [], caps = [], idx = 0,",
     r"""var videoEl = document.getElementById('lb-video');
    function mountVideo(url) {
      videoEl.textContent = '';
      var m = url.match(/(?:youtu\.be\/|youtube\.com\/(?:watch\?(?:[^#]*&)?v=|embed\/|shorts\/))([\w-]{11})/);
      if (m) {
        var f = document.createElement('iframe');
        f.src = 'https://www.youtube-nocookie.com/embed/' + m[1] + '?rel=0';
        f.title = 'Project video'; f.allowFullscreen = true;
        f.setAttribute('allow', 'accelerometer; encrypted-media; picture-in-picture; fullscreen');
        f.setAttribute('referrerpolicy', 'strict-origin-when-cross-origin');
        videoEl.appendChild(f);
      } else if (/\.(mp4|webm|mov|m4v)(\?|#|$)/i.test(url)) {
        var v = document.createElement('video');
        v.controls = true; v.playsInline = true; v.preload = 'metadata'; v.src = url;
        videoEl.appendChild(v);
      } else {
        var a = document.createElement('a');
        a.href = url; a.target = '_blank'; a.rel = 'noopener noreferrer'; a.textContent = 'Open the video \u2197';
        videoEl.appendChild(a);
      }
      videoEl.hidden = false;
    }
    var pics = [], caps = [], vids = [], idx = 0,""")
swap("show a video",
     "img.src = pics[idx];",
     "videoEl.textContent = ''; videoEl.hidden = true;\n"
     "      if (vids[idx]) { img.onload = img.onerror = null; img.removeAttribute('src'); mountVideo(vids[idx]); }\n"
     "      else img.src = pics[idx];")
swap("read videos",
     "caps = Array.prototype.map.call(card.querySelectorAll('.gal li'), function (li) { return li.getAttribute('data-caption') || ''; });",
     "caps = Array.prototype.map.call(card.querySelectorAll('.gal li'), function (li) { return li.getAttribute('data-caption') || ''; });\n"
     "      vids = Array.prototype.map.call(card.querySelectorAll('.gal li'), function (li) { return li.getAttribute('data-video') || ''; });\n"
     "      pics = pics.map(function (p) { return p || ''; });")
swap("stop video on close",
     "img.removeAttribute('src'); }, 220);",
     "img.removeAttribute('src'); videoEl.textContent = ''; }, 220);", required=False)

for k, n in report:
    print(f"  {k:<8} {n}")
if any(k == "MISSED" for k, _ in report):
    print("\nSome parts did not match your file, so NOTHING was changed.")
    print("Attach your projects.html to the chat and I will adapt the patch.")
    sys.exit(1)

shutil.copy(PATH, "projects.before-video.html")
open(PATH, "w", encoding="utf-8").write(s)
print("\nDone. Backup saved as projects.before-video.html.")