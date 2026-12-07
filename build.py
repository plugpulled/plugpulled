"""Builds the GitHub profile: README.md and the graphics in assets/, in the theme of plugpulled.com.

    pip install fonttools
    python build.py             # everything
    python build.py --log-only  # just the activity graphic (the daily GitHub Action runs this)

Edit the content below and run it again. Text is drawn as shapes, so the graphics look the same
for every visitor and depend on no outside image service.
"""

import json
import random
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont

LOGIN = 'plugpulled'
ROOT = Path(__file__).parent
ASSETS = ROOT / 'assets'
FONTS = ROOT / '.fonts'  # downloaded when needed, not committed

# ------------------------------------------------------------------ content

ROLE = 'Technical Lead - Frontend (Full Stack)'
NAME = 'Hanif Roshan'
TYPED = [
    'React · React Native · TypeScript',
    'Design systems and developer tooling',
    'Agentic coding · custom skills · MCP',
    'Made in Madras',
]
LINKS = [
    ('website', 'plugpulled.com', 'https://plugpulled.com', 'globe'),
    ('resume', 'Resume', 'https://plugpulled.com/resume/', 'doc'),
    ('linkedin', 'LinkedIn', 'https://www.linkedin.com/in/meetajhu', 'in'),
]

ABOUT_WIDE = """const hanif = {
  role: "Technical Lead - Frontend (Full Stack)",
  at: "Everstage",
  location: "Chennai, India · open to remote",
  focus: ["Frontend", "Mobile", "UI/UX", "Developer tooling"],
  building: {
    everstage: "React web app and React Native mobile app",
    superfan: "Ceiling fans in Apple Home, over local Wi-Fi",
    plugpulled: "Browser tools that keep your files local",
  },
  agentic: ["Agentic coding", "Custom agent skills", "MCP"],
  speaks: ["English", "Tamil", "Hindi", "Urdu"],
  offHours: ["Gaming", "Hardware modding", "VR", "Display tech"],
};"""

ABOUT_NARROW = """const hanif = {
  role: "Tech Lead - Frontend",
  at: "Everstage",
  location: "Chennai, India",
  focus: [
    "Frontend", "Mobile",
    "UI/UX", "Developer tooling",
  ],
  agentic: [
    "Agentic coding",
    "Custom agent skills", "MCP",
  ],
  speaks: [
    "English", "Tamil",
    "Hindi", "Urdu",
  ],
  offHours: [
    "Gaming", "Hardware modding",
    "VR", "Display tech",
  ],
};"""

PATH = [
    ('2009', 'Mughil Media', ['Game developer', 'Unreal Engine 3']),
    ('2010', 'Aziwa', ['Mobile and web', 'Android · iOS']),
    ('2013', 'Pixel Factory', ['Web and games', 'Unity']),
    ('2014', 'Freelance', ['Web and mobile', 'for clients']),
    ('2015', 'Vakilsearch', ['Tech Lead', 'Frontend']),
    ('2021', 'Everstage', ['Tech Lead', 'Full Stack']),
]

# (file, tag, title, description, technologies, link)
WORK = [
    ('everstage', 'WEB AND MOBILE', 'Everstage',
     'Helped grow the product from 0 to 10,000+ customers. React web app, React Native app and the frontend tooling.',
     ['React', 'React Native', 'Django'], 'https://app.everstage.com'),
    ('superfan', 'OPEN SOURCE · HOMEBRIDGE VERIFIED', 'homebridge-superfan',
     'Superfan smart ceiling fans in Apple Home and Siri, over your home Wi-Fi. An unofficial plugin.',
     ['TypeScript', 'Homebridge'], 'https://github.com/plugpulled/homebridge-superfan'),
    ('tools', 'SIDE PROJECT', 'plugpulled.com',
     'Audio and video converters and an image comparison slider that run in your browser. Files stay with you.',
     ['React', 'FFmpeg WASM', 'three.js'], 'https://plugpulled.com'),
    ('vakilsearch', 'WEB AND MOBILE · 2015-2021', 'Vakilsearch',
     '540+ service pages in Next.js, the Libra and Helpdesk web apps, and my first React Native app, now Zolvit.',
     ['Next.js', 'React', 'Rails'], 'https://vakilsearch.com'),
    ('template', 'OPEN SOURCE · {stars} STARS', 'react-spa-template',
     'A starter for single page apps with React and React Router, running on the webpack dev server.',
     ['React', 'webpack'], 'https://github.com/plugpulled/react-spa-template'),
    ('early', 'ANDROID · 2010-2013', 'Early apps',
     'Mosque Finder (now Masjid Finder) and Halal Food Finder, built for Android 2.0 and still on Google Play.',
     ['Java', 'Android SDK'], 'https://play.google.com/store/apps/details?id=com.food.halalfoodfinder'),
]

STACK = [
    ('Frontend', ['HTML', 'CSS', 'JavaScript', 'TypeScript', 'React', 'Next.js', 'Gatsby', 'Redux', 'Redux Toolkit',
                  'MobX', 'Emotion', 'React Query', 'Axios', 'GraphQL (Apollo)', 'WebSockets', 'Webpack', 'Vite',
                  'Middleman', 'Tauri', 'jQuery', 'Moment.js', 'date-fns', 'FullCalendar']),
    ('Mobile', ['React Native', 'Expo', 'Flutter', 'Android (Java)', 'iOS (Objective-C)']),
    ('Backend', ['Python', 'Django', 'Node (Express, Nest)', 'Ruby on Rails', 'PostgreSQL', 'Rust']),
    ('Tooling', ['Storybook', 'Datadog', 'ESLint', 'Prettier', 'pnpm', 'GitHub CI', 'Monorepo', 'WCAG']),
    ('Platforms', ['Salesforce LWC']),
    ('Agentic AI', ['Agentic coding', 'Custom agent skills', 'MCP (Model Context Protocol)']),
]

# ------------------------------------------------------------------ theme

BG, INK, BODY, MUTE = '#07090d', '#eef2f0', '#c9d2ce', '#9aa6a2'
CARD, LINE = '#10151b', '#2a323b'
ACC, SUP, GOLD, GLASS = '#ff6b4a', '#4fd1c5', '#ffd166', '#0b2430'


# ------------------------------------------------------------------ fonts

def fetch(url):
    request = urllib.request.Request(url, headers={'User-Agent': 'profile-build'})
    with urllib.request.urlopen(request, timeout=30) as response:
        return response.read()


class Face:
    """A font, downloaded the first time it is used."""

    def __init__(self, key, family, weight):
        self.key, self.family, self.weight = key, family, weight
        self.loaded = False

    def load(self):
        if self.loaded:
            return
        path = FONTS / f'{self.key}.ttf'
        if not path.exists():
            FONTS.mkdir(exist_ok=True)
            css = fetch(f'https://fonts.googleapis.com/css2?family={self.family}:wght@{self.weight}').decode()
            path.write_bytes(fetch(re.search(r'url\((https:[^)]+\.ttf)\)', css).group(1)))
        font = TTFont(path)
        self.upm = font['head'].unitsPerEm
        self.cmap = font.getBestCmap()
        self.glyphs = font.getGlyphSet()
        self.loaded = True

    def glyph(self, char):
        self.load()
        name = self.cmap.get(ord(char))
        if name is None:
            raise ValueError(f'{self.key} has no glyph for {char!r}')
        return name

    def width(self, text, size):
        self.load()
        return sum(self.glyphs[self.glyph(c)].width for c in text) * size / self.upm


syne8 = Face('syne800', 'Syne', 800)
syne6 = Face('syne600', 'Syne', 600)
inter4 = Face('inter400', 'Inter', 400)
inter6 = Face('inter600', 'Inter', 600)
mono = Face('mono400', 'JetBrains+Mono', 400)


class Svg:
    """One graphic. Each glyph is stored once and reused wherever the letter appears."""

    def __init__(self, width, height, title):
        self.w, self.h, self.title = width, height, title
        self.defs, self.css, self.body = {}, [], []

    def add(self, markup):
        self.body.append(markup)

    def text(self, face, text, x, y, size, fill, anchor='start'):
        if anchor != 'start':
            x -= face.width(text, size) * (1 if anchor == 'end' else 0.5)
        face.load()
        scale = size / face.upm
        pen_x, uses = 0, []
        for char in text:
            name = face.glyph(char)
            ref = f'{face.key}-{ord(char):x}'
            if ref not in self.defs:
                pen = SVGPathPen(face.glyphs)
                face.glyphs[name].draw(pen)
                self.defs[ref] = pen.getCommands()
            if self.defs[ref]:
                uses.append(f'<use href="#{ref}" x="{pen_x}"/>')
            pen_x += face.glyphs[name].width
        self.add(f'<g fill="{fill}" transform="translate({x:.1f} {y:.1f}) scale({scale:.5f} {-scale:.5f})">{"".join(uses)}</g>')
        return pen_x * scale

    def save(self, name):
        defs = ''.join(f'<path id="{k}" d="{d}"/>' for k, d in self.defs.items() if d)
        style = ''.join(self.css)
        if style:
            style = f'<style>{style}@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}</style>'
        title = self.title.replace('&', '&amp;').replace('<', '&lt;')
        svg = (f'<svg xmlns="http://www.w3.org/2000/svg" width="{self.w}" height="{self.h}" viewBox="0 0 {self.w} {self.h}" role="img">'
               f'<title>{title}</title><defs>{defs}</defs>{style}{"".join(self.body)}</svg>')
        ASSETS.mkdir(exist_ok=True)
        (ASSETS / f'{name}.svg').write_text(svg, encoding='utf-8', newline='\n')


def panel(svg, stars=40, seed=1, clear=(), twinkle=False):
    """Dark rounded background with stars. `clear` lists boxes (x, y, w, h) kept free of them."""
    svg.add(f'<rect x=".5" y=".5" width="{svg.w - 1}" height="{svg.h - 1}" rx="16" fill="{BG}" stroke="{LINE}"/>')
    rand = random.Random(seed)
    placed = 0
    if twinkle:
        svg.css.append('.tw{animation:tw 2.6s ease-in-out infinite alternate}@keyframes tw{to{opacity:.08}}')
    for _ in range(stars * 20):
        if placed == stars:
            break
        x, y = rand.uniform(8, svg.w - 8), rand.uniform(8, svg.h - 8)
        if any(a <= x <= a + w and b <= y <= b + h for a, b, w, h in clear):
            continue
        colour = rand.choice([SUP, ACC, INK, INK])
        extra = f' class="tw" style="animation-delay:-{rand.uniform(0, 5):.1f}s"' if twinkle and rand.random() < 0.45 else ''
        svg.add(f'<circle{extra} cx="{x:.1f}" cy="{y:.1f}" r="{0.5 + rand.random() ** 2 * 1.5:.2f}" fill="{colour}" opacity="{rand.uniform(0.25, 0.8):.2f}"/>')
        placed += 1


def gradient(svg, name, x1, x2, stops):
    marks = ''.join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops)
    svg.add(f'<linearGradient id="{name}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0">{marks}</linearGradient>')
    return f'url(#{name})'


def heading(svg, title, x, y):
    end = x + svg.text(syne8, title, x, y, 22, INK) + 18
    fill = gradient(svg, 'rule', end, svg.w - x, [(0, SUP, 1), (0.6, ACC, 0.45), (1, ACC, 0)])
    svg.add(f'<rect x="{end:.1f}" y="{y - 9}" width="{svg.w - x - end:.1f}" height="1.5" fill="{fill}"/>')


def chips(svg, items, x, y, right, size=12.5):
    """Lays out pills from (x, y), wrapping before `right`. Returns the bottom of the last row."""
    height, left = size * 2, x
    for item in items:
        width = inter4.width(item, size) + size * 1.6
        if x + width > right and x > left:
            x, y = left, y + height + 7
        svg.add(f'<rect x="{x:.1f}" y="{y:.1f}" width="{width:.1f}" height="{height}" rx="{height / 2}" fill="{CARD}" stroke="{LINE}"/>')
        svg.text(inter4, item, x + width / 2, y + height / 2 + size * 0.36, size, INK, 'middle')
        x += width + 7
    return y + height


def wrap(face, text, size, width):
    lines, line = [], ''
    for word in text.split():
        trial = f'{line} {word}'.strip()
        if face.width(trial, size) > width and line:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]


ROCKET = (f'<path d="M40 74 Q44 88 50 98 Q56 88 60 74 Z" fill="{ACC}"/><path d="M45 74 Q47 82 50 88 Q53 82 55 74 Z" fill="{GOLD}"/>'
          f'<path d="M37 52 L22 76 L40 70 Z M63 52 L78 76 L60 70 Z" fill="{ACC}"/>'
          f'<path d="M50 4 C67 18 71 48 62 75 H38 C29 48 33 18 50 4 Z" fill="{INK}"/>'
          f'<path d="M50 4 C57 10 61 15 63 21 H37 C39 15 43 10 50 4 Z" fill="{ACC}"/>'
          f'<circle cx="50" cy="39" r="9" fill="{GLASS}" stroke="{SUP}" stroke-width="4"/>')

SATELLITE = (f'<path d="M30 50 H70" stroke="{MUTE}" stroke-width="4"/>'
             + ''.join(f'<rect x="{x}" y="38" width="29" height="24" rx="2" fill="#1d5f7a" stroke="{SUP}" stroke-width="1.5"/>'
                       f'<path d="M{x + 9.7} 38 v24 M{x + 19.3} 38 v24 M{x} 50 h29" stroke="{SUP}" opacity=".7"/>' for x in (3, 68))
             + f'<path d="M50 37 V26" stroke="{MUTE}" stroke-width="3"/><path d="M35 17 Q50 39 65 17 Z" fill="{INK}"/>'
               f'<rect x="38" y="36" width="24" height="30" rx="5" fill="{INK}"/><rect x="38" y="50" width="24" height="7" fill="{ACC}"/>')


def art(svg, shapes, x, y, size, angle, cls=''):
    scale = size / 100
    svg.add(f'<g class="{cls}"><g transform="translate({x} {y}) scale({scale}) rotate({angle} 50 50)">{shapes}</g></g>')


# ------------------------------------------------------------------ graphics

def hero(narrow=False):
    w, h = (420, 266) if narrow else (880, 300)
    pad = 24 if narrow else 48
    svg = Svg(w, h, f'{NAME}, {ROLE}')
    typed_size = 14.5 if narrow else 18
    typed_y = 228 if narrow else 258
    panel(svg, stars=55 if narrow else 130, seed=7, twinkle=True,
          clear=[(pad - 8, 30, 360 if narrow else 660, 138 if narrow else 162), (pad - 8, typed_y - 26, 380 if narrow else 480, 40)])
    svg.css.append('.float{animation:float 4s ease-in-out infinite alternate}@keyframes float{to{transform:translateY(-12px)}}'
                   '.drift{animation:drift 9s ease-in-out infinite alternate}@keyframes drift{to{transform:translate(-22px,8px)}}')
    if narrow:
        art(svg, ROCKET, 332, 14, 66, 38, 'float')
        svg.text(inter6, ROLE, pad, 80, 13, SUP)
        svg.text(syne8, NAME, pad, 124, 33, INK)
        x = pad + svg.text(syne6, 'Building', pad, 160, 16, ACC)
        svg.text(syne6, ' web and mobile products', x, 160, 16, INK)
        if x + syne6.width(' web and mobile products', 16) > w - pad:
            raise ValueError('phone headline is too wide for one line')
        line_y = 188
    else:
        art(svg, ROCKET, 736, 46, 112, 38, 'float')
        art(svg, SATELLITE, 700, 215, 58, -12, 'drift')
        svg.text(inter6, ROLE, pad, 70, 17, SUP)
        svg.text(syne8, NAME, pad - 2, 140, 60, INK)
        x = pad
        for part, colour in (('Building', ACC), (' web and mobile products', INK)):
            x += svg.text(syne6, part, x, 184, 22, colour)
        line_y = 214
    fill = gradient(svg, 'hero-rule', pad, w - pad, [(0, SUP, 1), (0.7, ACC, 0.7), (1, ACC, 0)])
    svg.add(f'<rect x="{pad}" y="{line_y}" width="{w - pad * 2}" height="1.5" fill="{fill}"/>')

    # the line that types itself: a cover the colour of the panel slides off each phrase in turn
    svg.text(inter6, '>', pad, typed_y, typed_size, ACC)
    left = pad + inter6.width('> ', typed_size) + 2
    slot = 100 / len(TYPED)
    total = 4 * len(TYPED)
    for i, phrase in enumerate(TYPED):
        width = inter4.width(phrase, typed_size)
        start, typed, end = i * slot, (i + 0.38) * slot, (i + 1) * slot
        show = f'0%{{opacity:{int(i == 0)}}}' + (f'{start:.2f}%{{opacity:1}}' if i else '') + (
            f'{end:.2f}%{{opacity:0}}' if end < 100 else '') + f'100%{{opacity:{int(i == len(TYPED) - 1)}}}'
        svg.css.append(f'.l{i}{{opacity:{int(i == 0)};animation:s{i} {total}s step-end infinite}}@keyframes s{i}{{{show}}}'
                       f'.c{i}{{animation:t{i} {total}s infinite;transform:translateX({width + 3:.1f}px)}}'
                       f'@keyframes t{i}{{0%,{start:.2f}%{{transform:translateX(0);animation-timing-function:steps({len(phrase)})}}'
                       f'{typed:.2f}%,100%{{transform:translateX({width + 3:.1f}px)}}}}')
        svg.add(f'<g class="l{i}">')
        svg.text(inter4, phrase, left, typed_y, typed_size, BODY)
        svg.add(f'<g class="c{i}"><rect x="{left - 1:.1f}" y="{typed_y - typed_size - 2}" width="{width + 4:.1f}" height="{typed_size + 8}" fill="{BG}"/>'
                f'<rect x="{left:.1f}" y="{typed_y - typed_size + 1}" width="2" height="{typed_size + 2}" fill="{ACC}"/></g></g>')
    svg.save('hero-narrow' if narrow else 'hero')


def button(key, label, icon):
    width = round(inter6.width(label, 14) + 62)
    svg = Svg(width, 40, label)
    colour = ACC if key == 'website' else SUP
    svg.add(f'<rect x="1" y="1" width="{width - 2}" height="38" rx="19" fill="{BG}" stroke="{colour}" stroke-width="1.5"/>')
    stroke = f'fill="none" stroke="{colour}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"'
    shapes = {
        'globe': f'<g {stroke}><circle cx="26" cy="20" r="8"/><ellipse cx="26" cy="20" rx="3.6" ry="8"/><path d="M18 20h16"/></g>',
        'doc': f'<g {stroke}><path d="M20 11h8l5 5v13H20z M28 11v5h5 M23 21h7 M23 25h7"/></g>',
        'in': f'<rect x="18" y="12" width="16" height="16" rx="3" fill="{colour}"/>',
    }
    svg.add(shapes[icon])
    if icon == 'in':
        svg.text(inter6, 'in', 26, 24.5, 11.5, BG, 'middle')
    svg.text(inter6, label, 44, 25, 14, INK)
    svg.save(f'btn-{key}')


TOKEN = re.compile(r'(?P<string>"[^"]*")|(?P<keyword>\bconst\b)|(?P<key>\b\w+(?=:))|(?P<other>\w+|\s+|.)')


def about(narrow=False):
    lines = (ABOUT_NARROW if narrow else ABOUT_WIDE).split('\n')
    w, size, step = (420, 13, 20) if narrow else (880, 14.5, 23)
    h = 66 + step * len(lines) + 8
    svg = Svg(w, h, 'About me')
    panel(svg, stars=14, seed=3, clear=[(10, 40, w * 0.8, h)])
    for i, colour in enumerate((ACC, GOLD, SUP)):
        svg.add(f'<circle cx="{24 + i * 18}" cy="22" r="5" fill="{colour}"/>')
    svg.text(mono, 'hanif.ts', w - 24, 27, 13, MUTE, 'end')
    svg.add(f'<path d="M1 42.5H{w - 1}" stroke="{LINE}"/>')
    colours = {'string': BODY, 'keyword': ACC, 'key': SUP, 'other': MUTE}
    advance = mono.width(' ', size)
    for row, line in enumerate(lines):
        x = 24
        for match in TOKEN.finditer(line):
            token, kind = match.group(), match.lastgroup
            if not token.isspace():
                svg.text(mono, token, x, 70 + row * step, size, GOLD if token == 'hanif' else colours[kind])
            x += advance * len(token)
        if x > w - 12:
            raise ValueError(f'about line too long: {line}')
    svg.save('about-narrow' if narrow else 'about')


def flight_path(narrow=False):
    if narrow:
        w, step = 420, 66
        h = 76 + step * len(PATH)
        svg = Svg(w, h, 'Flight path')
        panel(svg, stars=26, seed=11, clear=[(10, 20, 330, h)])
        heading(svg, 'Flight path', 24, 42)
        svg.add(f'<linearGradient id="rail" gradientUnits="userSpaceOnUse" x1="0" y1="80" x2="0" y2="{h - 40}">'
                f'<stop offset="0" stop-color="{ACC}"/><stop offset="1" stop-color="{SUP}"/></linearGradient>')
        svg.add(f'<rect x="111" y="80" width="2" height="{step * (len(PATH) - 1)}" fill="url(#rail)"/>')
        for i, (year, company, role) in enumerate(reversed(PATH)):
            y = 80 + i * step
            colour = ACC if i == 0 else SUP
            svg.text(syne8, year, 24, y + 6, 17, ACC if i == 0 else INK)
            svg.add(f'<circle cx="112" cy="{y}" r="7" fill="{BG}" stroke="{colour}" stroke-width="3"/>')
            svg.text(inter6, company, 134, y + 2, 15, INK)
            svg.text(inter4, ' · '.join(role), 134, y + 23, 13, MUTE)
    else:
        w, h = 880, 262
        svg = Svg(w, h, 'Flight path')
        panel(svg, stars=48, seed=11, clear=[(20, 20, 840, 226)])
        heading(svg, 'Flight path', 36, 46)
        rail = gradient(svg, 'rail', 36, 844, [(0, SUP, 0), (0.08, SUP, 1), (0.92, ACC, 1), (1, ACC, 0)])
        svg.add(f'<rect x="36" y="151" width="808" height="2" fill="{rail}"/>')
        svg.css.append('.fly{animation:fly 11s cubic-bezier(.4,0,.3,1) infinite}'
                       '@keyframes fly{0%{transform:translateX(0);opacity:0}8%{opacity:1}80%{opacity:1}92%,100%{transform:translateX(735px);opacity:0}}'
                       '.glow{animation:glow 1.8s ease-in-out infinite alternate}@keyframes glow{to{opacity:.12}}')
        art(svg, ROCKET, 36, 138, 28, 90, 'fly')
        for i, (year, company, role) in enumerate(PATH):
            x = 58 + i * 136
            latest = i == len(PATH) - 1
            colour = ACC if latest else SUP
            svg.text(syne8, year, x - 8, 120, 27, ACC if latest else INK)
            if latest:
                svg.add(f'<circle class="glow" cx="{x}" cy="152" r="15" fill="{ACC}" opacity=".35"/>')
            svg.add(f'<circle cx="{x}" cy="152" r="8" fill="{BG}" stroke="{colour}" stroke-width="3"/>')
            svg.text(inter6, company, x - 8, 192, 14.5, INK)
            for j, line in enumerate(role):
                svg.text(inter4, line, x - 8, 213 + j * 18, 12.5, MUTE)
    svg.save('flight-path-narrow' if narrow else 'flight-path')


def title_strip(narrow=False):
    w = 420 if narrow else 880
    svg = Svg(w, 62, 'Featured work')
    panel(svg, stars=12 if narrow else 24, seed=5, clear=[(14, 6, w - 28, 50)])
    heading(svg, 'Featured work', 24 if narrow else 36, 39)
    svg.save('title-work-narrow' if narrow else 'title-work')


def work_cards(stars):
    for index, (key, tag, title, description, tech, _) in enumerate(WORK):
        w, h = 410, 214
        svg = Svg(w, h, f'{title}: {description}')
        panel(svg, stars=18, seed=20 + index, clear=[(14, 14, 372, 186)])
        edge = gradient(svg, 'edge', 20, w - 20, [(0, SUP, 0.9), (1, ACC, 0.9)])
        svg.add(f'<rect x="20" y="0" width="{w - 40}" height="2.5" rx="1" fill="{edge}"/>')
        svg.text(inter6, tag.format(stars=stars), 22, 34, 11.5, SUP)
        svg.text(syne8, title, 22, 66, 19 if len(title) > 16 else 21, INK)
        lines = wrap(inter4, description, 13.5, w - 44)
        if len(lines) > 3:
            raise ValueError(f'{title}: description needs {len(lines)} lines, 3 fit')
        for i, line in enumerate(lines):
            svg.text(inter4, line, 22, 94 + i * 20.5, 13.5, BODY)
        chips(svg, tech, 22, 166, w - 56, 11.5)
        svg.add(f'<path d="M{w - 38} 189 l13 -13 m-10 0 h10 v10" fill="none" stroke="{ACC}" stroke-width="2" stroke-linecap="round"/>')
        svg.save(f'card-{key}')


def stack(narrow=False):
    w, pad = (420, 24) if narrow else (880, 36)

    def draw(svg):
        y = 72
        for i, (group, items) in enumerate(STACK):
            if i:
                svg.add(f'<path d="M{pad} {y - 9.5}H{w - pad}" stroke="{LINE}"/>')
            svg.text(inter6, group, pad, y + 17, 13.5, SUP)
            y = chips(svg, items, pad if narrow else 156, y + 28 if narrow else y, w - pad) + 20
        return y

    height = round(draw(Svg(w, 10, ''))) + 4  # first pass only measures
    svg = Svg(w, height, 'Tech stack')
    panel(svg, stars=16, seed=13, clear=[(14, 56, w - 28, height)])
    heading(svg, 'Tech stack', pad, 44)
    draw(svg)
    svg.save('stack-narrow' if narrow else 'stack')


def footer(narrow=False):
    w = 420 if narrow else 880
    half = w // 2
    svg = Svg(w, 110, 'Made in Madras')
    panel(svg, stars=26 if narrow else 46, seed=23, twinkle=True, clear=[(half - 130, 16, 260, 50)])
    svg.text(syne8, 'Made in Madras', half, 48, 19 if narrow else 21, INK, 'middle')
    wave = gradient(svg, 'wave', 0, w, [(0, SUP, 0.75), (1, ACC, 0.75)])
    svg.css.append(f'.wave{{animation:wave 9s linear infinite}}@keyframes wave{{to{{transform:translateX(-{half}px)}}}}')
    curve = 'M0 84' + f' q{half // 4} -22 {half // 2} 0 t{half // 2} 0' * 3
    svg.add(f'<clipPath id="inside"><rect x="1" y="1" width="{w - 2}" height="108" rx="15"/></clipPath><g clip-path="url(#inside)">'
            f'<g class="wave"><path d="{curve} V112 H0 Z" fill="{wave}" opacity=".22"/>'
            f'<path d="{curve}" fill="none" stroke="{wave}" stroke-width="2"/></g></g>')
    svg.save('footer-narrow' if narrow else 'footer')


# ------------------------------------------------------------------ activity

def contributions():
    """The year of activity exactly as visitors see it on the public profile page."""
    html = fetch(f'https://github.com/users/{LOGIN}/contributions').decode()
    cells = {}
    for tag in re.findall(r'<td[^>]*data-date="[^>]*>', html):
        attrs = dict(re.findall(r'([\w-]+)="([^"]*)"', tag))
        cells[attrs['id']] = (attrs['data-date'], int(attrs['data-level']))
    counts = {ref: 0 if n == 'No' else int(n.replace(',', ''))
              for ref, n in re.findall(r'<tool-tip[^>]*for="([^"]+)"[^>]*>\s*(No|[\d,]+) contributions?', html)}
    days = sorted((day, level, counts.get(ref, 0)) for ref, (day, level) in cells.items())
    if len(days) < 300 or len(counts) < 300:
        raise ValueError('GitHub changed its contributions page; the activity graphic was left as it was')
    return days


def flight_log(days, narrow=False):
    total = sum(n for _, _, n in days)
    active = sum(1 for _, _, n in days if n)
    longest = run = 0
    for _, _, n in days:
        run = run + 1 if n else 0
        longest = max(longest, run)

    first = date.fromisoformat(days[0][0])
    offset = (first.weekday() + 1) % 7  # columns are weeks starting on Sunday
    columns = [((date.fromisoformat(d) - first).days + offset) // 7 for d, _, _ in days]
    weeks = 26 if narrow else columns[-1] + 1
    skip = columns[-1] + 1 - weeks
    w, pitch = (420, 14.4) if narrow else (880, 15.2)
    left = (w - pitch * weeks) / 2 + pitch / 2
    top = 100 if narrow else 80
    h = round(top + pitch * 7 + (74 if narrow else 46))
    svg = Svg(w, h, f'{total} contributions in the last year, {active} active days, longest streak {longest} days')
    panel(svg, stars=12, seed=17, clear=[(14, 14, w - 28, h - 24)])
    heading(svg, 'Flight log', 24 if narrow else 36, 44)
    if narrow:
        svg.text(inter4, 'Last six months', 24, 72, 12.5, MUTE)
    svg.css.append('.tw{animation:tw 2.2s ease-in-out infinite alternate}@keyframes tw{to{opacity:.45}}')
    looks = [(1.4, '#2b333d'), (2.8, '#2f7f78'), (3.9, SUP), (4.8, GOLD), (5.8, ACC)]
    for (day, level, _), column in zip(days, columns):
        if column < skip:
            continue
        row = (date.fromisoformat(day).weekday() + 1) % 7
        radius, colour = looks[level]
        extra = f' class="tw" style="animation-delay:-{(column * 7 + row) % 23 / 5:.1f}s"' if level >= 3 else ''
        svg.add(f'<circle{extra} cx="{left + (column - skip) * pitch:.1f}" cy="{top + row * pitch:.1f}" r="{radius}" fill="{colour}"/>')
    parts = [(str(total), ' contributions in the last year'), (str(active), ' active days'), (str(longest), ' day longest streak')]
    size = 13.5
    if narrow:
        for i, (number, label) in enumerate(parts):
            y = h - 56 + i * 20
            x = 24 + svg.text(inter6, number, 24, y, size, INK)
            svg.text(inter4, label, x, y, size, MUTE)
    else:
        x = 36
        for number, label in parts:
            x += svg.text(inter6, number, x, h - 20, size, INK)
            x += svg.text(inter4, label, x, h - 20, size, MUTE) + 28
    svg.save('flight-log-narrow' if narrow else 'flight-log')


# ------------------------------------------------------------------ README

def picture(name, alt, href=None):
    markup = (f'<picture>\n  <source media="(max-width: 600px)" srcset="assets/{name}-narrow.svg">\n'
              f'  <img src="assets/{name}.svg" width="100%" alt="{alt}">\n</picture>')
    return f'<a href="{href}">\n{markup}\n</a>' if href else markup


def readme():
    about_alt = (f'{ROLE} at Everstage, in Chennai, India, open to remote. Focus: frontend, mobile, UI/UX and developer tooling. '
                 'Agentic coding, custom agent skills and MCP. Speaks English, Tamil, Hindi and Urdu.')
    path_alt = 'Career: ' + '; '.join(f'{y} {c}, {" ".join(r)}' for y, c, r in PATH) + '.'
    stack_alt = ' '.join(f'{group}: {", ".join(items)}.' for group, items in STACK)
    buttons = '\n'.join(f'<a href="{href}"><img src="assets/btn-{key}.svg" height="40" alt="{label}"></a>'
                        for key, label, href, _ in LINKS)
    cards = '\n'.join(f'<a href="{href}"><img src="assets/card-{key}.svg" width="410" alt="{title}: {description}"></a>'
                      for key, _, title, description, _, href in WORK)
    text = f"""<!-- Generated by build.py: edit that file, not this one. -->
<div align="center">

{picture('hero', f'{NAME}, {ROLE}. Building web and mobile products.', 'https://plugpulled.com')}

<p>
{buttons}
</p>

{picture('about', about_alt)}

{picture('flight-path', path_alt, 'https://plugpulled.com/resume/')}

{picture('title-work', 'Featured work')}

<p>
{cards}
</p>

{picture('stack', stack_alt)}

{picture('flight-log', 'Contribution activity over the last year')}

{picture('footer', 'Made in Madras')}

</div>
"""
    (ROOT / 'README.md').write_text(text, encoding='utf-8', newline='\n')


def star_count():
    try:
        return json.loads(fetch(f'https://api.github.com/repos/{LOGIN}/react-spa-template'))['stargazers_count']
    except Exception:
        return 21


def main():
    days = contributions()
    flight_log(days)
    flight_log(days, narrow=True)
    if '--log-only' in sys.argv:
        return
    for narrow in (False, True):
        hero(narrow)
        about(narrow)
        flight_path(narrow)
        stack(narrow)
        title_strip(narrow)
        footer(narrow)
    for key, label, _, icon in LINKS:
        button(key, label, icon)
    work_cards(star_count())
    readme()


if __name__ == '__main__':
    main()
