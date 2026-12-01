"""Refresh public STEM teaching links without credentials or third-party packages."""
from __future__ import annotations
import argparse
import json
import re
from datetime import datetime
from html import escape
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urljoin, urlsplit
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

HOST = 'stem.elearning.unipd.it'
BASE = 'https://' + HOST
START, END = '<!-- TEACHING:START -->', '<!-- TEACHING:END -->'

class CourseLinks(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.active = None
        self.courses = {}
    def handle_starttag(self, tag, attrs):
        if tag != 'a':
            return
        url = urlsplit(urljoin(BASE, dict(attrs).get('href', '')))
        ids = parse_qs(url.query).get('id', [])
        if url.scheme == 'https' and url.hostname == HOST and url.path == '/course/view.php' and ids and ids[0].isdigit():
            self.active = [ids[0], []]
    def handle_data(self, text):
        if self.active:
            self.active[1].append(text)
    def handle_endtag(self, tag):
        if tag == 'a' and self.active:
            course_id, words = self.active
            title = re.sub(r'\s+', ' ', ''.join(words)).strip()
            if title and (course_id not in self.courses or len(title) > len(self.courses[course_id])):
                self.courses[course_id] = title
            self.active = None

def parse_courses(html):
    parser = CourseLinks()
    parser.feed(html)
    return parser.courses

def academic_start(today, start_month=9):
    return today.year if today.month >= start_month else today.year - 1

def title_year(title):
    match = re.search(r'\b(20\d{2})\s*[-–/]\s*(20\d{2})\b', title)
    if not match:
        match = re.search(r'\b(\d{2})\s*[/–-]\s*(\d{2})\b', title)
        if not match:
            return None
        first, second = (2000 + int(x) for x in match.groups())
    else:
        first, second = map(int, match.groups())
    return first if second == first + 1 else None

def describe(course_id, title, old=None):
    year = title_year(title)
    if old:
        return {**old, 'year': year if year is not None else old['year']}
    normal = title.casefold()
    families = [
        ('statistics', 'metodi statistici per la bioingegneria', 'Metodi statistici per la bioingegneria'),
        ('signals', 'elaborazione di segnali biologici', 'Elaborazione di segnali biologici'),
        ('healthcare', 'healthcare data management and analytics', 'Healthcare data management and analytics'),
        ('medical', 'medical big data sources and clinical decision support systems', 'Medical big data sources and clinical decision support systems'),
    ]
    for family, phrase, label in families:
        if phrase in normal:
            if family == 'statistics':
                branch = re.search(r'\(([AB])\)|INP9087105\s+([AB])\b', title, re.I)
                if branch:
                    label += ' (' + next(x for x in branch.groups() if x).upper() + ')'
            return {'id':course_id, 'year':year, 'family':family, 'title':label,
                    'subtitle':'PhD in Information Engineering' if family == 'healthcare' else 'Master’s degree in Bioengineering'}
    label = re.sub(r'\b20\d{2}\s*[-–/]\s*20\d{2}\b', '', title).strip(' -')
    return {'id':course_id,'year':year,'family':'other','title':label,'subtitle':'University of Padova'}

def select_courses(cached, profile, catalogues, config, today):
    current = academic_start(today, config.get('academicYearStartsMonth', 9))
    allowed_years = set(range(current - config.get('keepAcademicYears', 2) + 1, current + 1))
    known = {c['id']:c for c in cached}
    # Membership comes from the author profile or explicit confirmation, never a title alone.
    candidates = set(known) | set(profile or {})
    selected = []
    for course_id in candidates:
        old = known.get(course_id)
        if profile is not None and course_id in profile:
            course = describe(course_id, profile[course_id], old)
        elif old:
            listing = catalogues.get(old['family'])
            # Missing/failed source preserves the last known record. A successful catalogue
            # omitting a course phases it out. A login requirement by itself is not a failure.
            if listing is not None and course_id not in listing:
                continue
            if listing is None and old['family'] == 'other' and profile is not None:
                continue
            course = old
        else:
            continue
        if course['year'] in allowed_years:
            selected.append(course)
    order = {'statistics':0,'signals':1,'medical':2,'healthcare':3}
    return sorted(selected, key=lambda c:(-c['year'],order.get(c['family'],4),c['title'],c['id']))

def render_teaching(courses):
    lines = ['<section class="el-teach" id="institutional-teach"><h2>Teaching</h2><p class="el-subtitle">Course materials and announcements on STEM Moodle (last two academic years)</p>']
    for year in sorted({c['year'] for c in courses}, reverse=True):
        lines.append(f'<div class="el-year"><strong>A.A. {year}/{str(year+1)[-2:]}</strong><div class="el-courses">')
        for course in (c for c in courses if c['year'] == year):
            url = BASE + '/course/view.php?id=' + course['id']
            lines.append(f'<div><a href="{escape(url, quote=True)}" target="_blank" rel="noopener">{escape(course["title"])} ↗</a><br><small>{escape(course["subtitle"])}</small></div>')
        lines.append('</div></div>')
    lines.append('</section>')
    return '\n'.join(lines)

def update_page(page, courses):
    text = page.read_text(encoding='utf-8')
    if text.count(START) != 1 or text.count(END) != 1:
        raise ValueError('Teaching section markers missing or ambiguous; page was not modified')
    before, remainder = text.split(START)
    _, after = remainder.split(END)
    page.write_text(before + START + '\n' + render_teaching(courses) + '\n' + END + after, encoding='utf-8')

def fetch_listing(url, is_profile=False):
    request = Request(url, headers={'User-Agent':'EnricoLongatoAcademicWebsite/1.0 (monthly public course-link refresh)'})
    with urlopen(request, timeout=30) as response:
        if urlsplit(response.url).hostname != HOST or '/login/' in response.url:
            raise ValueError('Catalogue unavailable to public requests')
        html = response.read(4_000_001)
        if len(html) > 4_000_000:
            raise ValueError('Catalogue response too large')
        html = html.decode('utf-8', errors='replace')
    courses = parse_courses(html)
    if is_profile and 'Enrico Longato' not in html:
        raise ValueError('Unexpected profile response')
    if not courses and not re.search(r'(?:Risultati della ricerca|Search results)\s*:\s*0|No courses found|Nessun corso', html, re.I):
        raise ValueError('Empty or changed catalogue layout')
    return courses

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    parser.add_argument('--offline', action='store_true', help='Only apply the academic-year window using saved data')
    args = parser.parse_args()
    config = json.loads((args.root/'config/teaching.json').read_text(encoding='utf-8'))
    data_path = args.root/'data/teaching.json'
    data = json.loads(data_path.read_text(encoding='utf-8'))
    today = datetime.now(ZoneInfo('Europe/Rome')).date()
    profile, catalogues, failures = None, {}, []
    if not args.offline:
        for name, url in [('profile',config['profile']), *config['catalogues'].items()]:
            try:
                listing = fetch_listing(url, is_profile=name == 'profile')
                if name == 'profile':
                    profile = listing
                else:
                    catalogues[name] = listing
            except Exception as error:
                failures.append(name)
                print(f'::warning::Teaching source {name}: {error}. Retaining saved links for this source.')
    courses = select_courses(data['courses'], profile, catalogues, config, today)
    updated = {**data, 'courses':courses}
    if not args.offline and not failures:
        updated['checked'] = today.isoformat()
    page = args.root/'public/index.html'
    update_page(page, courses)
    data_path.write_text(json.dumps(updated,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(f'{len(courses)} courses in the current/previous academic years. Source failures: {len(failures)}.')

if __name__ == '__main__':
    main()
