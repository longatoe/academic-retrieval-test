"""Credential-free retrieval experiment; never writes or deploys the website.

HTTP first, then an ordinary, ephemeral Chromium session when requested.
Access challenges are reported, never solved or bypassed. No proxies, paid
services, browser cookies, saved credentials or LLM APIs are used.
"""
from __future__ import annotations

import argparse
from datetime import datetime, timezone
from html.parser import HTMLParser
from http.cookiejar import CookieJar
import json
import os
from pathlib import Path
import re
import time
from urllib.error import HTTPError
from urllib.parse import parse_qs, urlencode, urlsplit
from urllib.request import build_opener, HTTPCookieProcessor, Request

USER_AGENT = 'EnricoLongatoAcademicWebsite/0.1 (public academic profile retrieval test)'
MAX_BYTES = 8_000_000

class Node:
    def __init__(self, tag='', attrs=()):
        self.tag, self.attrs, self.children = tag, dict(attrs), []
    def text(self):
        if self.tag in {'script','style'}:
            return ''
        return re.sub(r'\s+', ' ', ' '.join(x.text() if isinstance(x, Node) else x for x in self.children)).strip()
    def find(self, *, tag=None, ident=None, cls=None):
        found = []
        for item in self.children:
            if not isinstance(item, Node):
                continue
            if ((tag is None or item.tag == tag) and
                (ident is None or item.attrs.get('id') == ident) and
                (cls is None or cls in item.attrs.get('class', '').split())):
                found.append(item)
            found.extend(item.find(tag=tag, ident=ident, cls=cls))
        return found

class Tree(HTMLParser):
    VOID = {'area','base','br','col','embed','hr','img','input','link','meta','param','source','track','wbr'}
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.root = Node()
        self.stack = [self.root]
        self.feed(html)
    def handle_starttag(self, tag, attrs):
        node = Node(tag, attrs)
        self.stack[-1].children.append(node)
        if tag not in self.VOID:
            self.stack.append(node)
    def handle_startendtag(self, tag, attrs):
        self.stack[-1].children.append(Node(tag, attrs))
    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, 0, -1):
            if self.stack[i].tag == tag:
                self.stack = self.stack[:i]
                break
    def handle_data(self, value):
        self.stack[-1].children.append(value)

def number(text):
    text = text.strip().replace(',', '').replace('\u202f', '').replace('\xa0', '')
    return int(text) if re.fullmatch(r'\d+', text) else None

def parse_scholar(html, config):
    root = Tree(html).root
    names = root.find(ident='gsc_prf_in')
    if not names or names[0].text().casefold() != config['name'].casefold():
        raise ValueError('Expected author profile is missing; not accepting an empty or challenge page')
    tables = root.find(ident='gsc_rsb_st')
    metrics = {}
    if tables:
        for row in tables[0].find(tag='tr'):
            cells = row.find(tag='td')
            if len(cells) >= 2:
                label = cells[0].text().casefold()
                if label in {'citations', 'h-index'}:
                    metrics[label.replace('-', '_')] = number(cells[1].text())
    if any(metrics.get(k) is None for k in ('citations','h_index')):
        raise ValueError('Scholar citation/h-index summary is incomplete')
    records = []
    for row in root.find(cls='gsc_a_tr'):
        titles = row.find(cls='gsc_a_at')
        if not titles:
            continue
        title = titles[0]
        query = parse_qs(urlsplit(title.attrs.get('href','')).query)
        citation_id = query.get('citation_for_view',[''])[0]
        if not citation_id.startswith(config['scholarId']+':'):
            raise ValueError('Unexpected author identifier in a publication')
        gray = row.find(cls='gs_gray')
        years = row.find(cls='gsc_a_y')
        cites = row.find(cls='gsc_a_ac')
        cite_text = cites[0].text() if cites else ''
        records.append({
            'scholar_id':citation_id.split(':',1)[1], 'title':title.text(),
            'authors':gray[0].text() if gray else '',
            'venue':gray[1].text() if len(gray)>1 else '',
            'year':number(years[0].text()) if years else None,
            'citations':number(cite_text.rstrip('*')) if cite_text else 0,
            'scholar_url':'https://scholar.google.com'+title.attrs['href'],
        })
    if not records:
        raise ValueError('No publications parsed; existing bibliography must be retained')
    more = root.find(ident='gsc_bpf_more')
    return {'author':names[0].text(), 'metrics':metrics, 'records':records,
            'has_more':bool(more and 'disabled' not in more[0].attrs)}

def parse_scopus(text, expected_name):
    """Only accept labelled, nearby metrics on the expected author's page."""
    if expected_name.casefold() not in text.casefold() and 'longato, enrico' not in text.casefold():
        raise ValueError('Author profile missing from the rendered page')
    metrics = {}
    for key, label in [('citations','Citations'),('documents','Documents'),('h_index',r'h[ -]?index')]:
        patterns = [rf'\b{label}\s*[:\n]?\s*([\d,]+)\b', rf'\b([\d,]+)\s*\n\s*{label}\b']
        for pattern in patterns:
            match = re.search(pattern, text, re.I)
            if match:
                value = number(match[1])
                if value is not None:
                    metrics[key] = value
                    break
    if set(metrics) != {'citations','documents','h_index'}:
        raise ValueError('Author page did not expose all three unambiguous metrics')
    if metrics['documents'] < 1 or metrics['h_index'] > metrics['documents']:
        raise ValueError('Inconsistent Scopus summary')
    return metrics

def parse_scimago(html):
    """Read the category/year/quartile table, never substitute a current best Q."""
    root = Tree(html).root
    series = {}
    for table in root.find(tag='table'):
        for row in table.find(tag='tr'):
            cells = [c.text() for c in row.find(tag='td')]
            if len(cells) >= 3:
                year = next((int(c) for c in cells if re.fullmatch(r'20\d{2}|19\d{2}', c)),None)
                q = next((int(c[1]) for c in cells if re.fullmatch(r'Q[1-4]', c)),None)
                category = next((c for c in cells if c and not re.fullmatch(r'Q[1-4]|20\d{2}|19\d{2}',c)),None)
                if year and q and category:
                    previous = series.get(str(year))
                    if previous is None or q < previous['q']:
                        series[str(year)] = {'q':q,'category':category}
    if not series:
        raise ValueError('No historical category/year/quartile table parsed')
    return series

def fetch(url, headers=None):
    opener = build_opener(HTTPCookieProcessor(CookieJar()))
    request = Request(url, headers={'User-Agent':USER_AGENT, **(headers or {})})
    try:
        response = opener.open(request,timeout=35)
    except HTTPError as error:
        response = error
    body = response.read(MAX_BYTES+1)
    if len(body)>MAX_BYTES:
        raise ValueError('Response exceeds size limit')
    encoding = response.headers.get_content_charset() or 'utf-8'
    return response.code, response.url, body.decode(encoding, errors='replace')

def challenge(html):
    sample = html[:100_000].casefold()
    return any(s in sample for s in ('<title>just a moment', 'verify you are human',
        'unusual traffic from your computer network', 'captcha', '<title>access denied'))

def safe_url(url):
    # Do not log OAuth state/authorization query parameters, cookies or API keys.
    part = urlsplit(url)
    return part.scheme+'://'+part.netloc+part.path

def attempt_http(source, url, config):
    started = time.monotonic()
    result = {'transport':'http','status':'unavailable'}
    try:
        status, final_url, html = fetch(url)
        result.update(http_status=status, final_url=safe_url(final_url), bytes=len(html.encode()))
        if challenge(html):
            result.update(status='access_challenge',reason='Access challenge detected; no bypass attempted')
        elif status != 200:
            result['reason'] = f'HTTP {status}'
        elif source == 'scholar':
            data = parse_scholar(html,config)
            all_records = data['records'][:]
            while data['has_more'] and len(all_records)<2000:
                time.sleep(2)
                paged_url = 'https://scholar.google.com/citations?'+urlencode({
                    'user':config['scholarId'],'hl':'en','cstart':len(all_records),'pagesize':100})
                code,_,body = fetch(paged_url)
                if code != 200 or challenge(body):
                    raise ValueError('Pagination failed: partial bibliography rejected')
                data = parse_scholar(body,config)
                before = len(all_records)
                known = {r['scholar_id'] for r in all_records}
                all_records.extend(r for r in data['records'] if r['scholar_id'] not in known)
                if len(all_records) == before:
                    raise ValueError('Pagination repeated records: completeness not established')
            if data['has_more']:
                raise ValueError('Pagination cap reached: incomplete bibliography rejected')
            data['records'] = all_records
            result.update(status='ok',data=data,complete=True)
        elif source == 'scopus':
            result.update(status='ok',data={'metrics':parse_scopus(Tree(html).root.text(),config['name'])})
        else:
            result.update(status='ok',data={'years':parse_scimago(html)})
    except Exception as error:
        result['reason'] = str(error)
    result['seconds'] = round(time.monotonic()-started,2)
    return result

def attempt_browser(browser, source, url, config, output):
    started = time.monotonic()
    result = {'transport':'chromium','status':'unavailable'}
    context = browser.new_context(locale='en-US')
    page = context.new_page()
    page.set_default_timeout(12000)
    try:
        response = page.goto(url,wait_until='domcontentloaded',timeout=45000)
        result['http_status'] = response.status if response else None
        if source == 'scholar':
            page.locator('#gsc_a_b').wait_for(timeout=15000)
            for _ in range(20):
                button = page.locator('#gsc_bpf_more')
                if not button.count() or not button.is_enabled():
                    break
                before = page.locator('.gsc_a_tr').count()
                button.click()
                page.wait_for_function('(n) => document.querySelectorAll(".gsc_a_tr").length > n',arg=before,timeout=15000)
            html = page.content()
            data = parse_scholar(html,config)
            if data['has_more']:
                raise ValueError('Incomplete bibliography after browser pagination')
            result.update(status='ok',data=data,complete=True)
        elif source == 'scopus':
            # A normal page load, without cookies from an interactive user session.
            try:
                page.wait_for_load_state('networkidle',timeout=15000)
            except Exception:
                pass
            text = page.locator('body').inner_text()
            if challenge(page.content()):
                result.update(status='access_challenge',reason='Access challenge detected; no bypass attempted')
            else:
                result.update(status='ok',data={'metrics':parse_scopus(text,config['name'])})
        else:
            try:
                page.wait_for_selector('table',timeout=12000)
            except Exception:
                pass
            html = page.content()
            if challenge(html):
                result.update(status='access_challenge',reason='Access challenge detected; no bypass attempted')
            else:
                result.update(status='ok',data={'years':parse_scimago(html)})
    except Exception as error:
        result['reason'] = str(error).split('Call log:')[0].strip()[:500]
    finally:
        result['final_url'] = safe_url(page.url)
        # Only page text and a screenshot: never cookies, tokens, headers or storage.
        try:
            title = page.title()
            result['page_title'] = title
            result['challenge_detected'] = challenge(page.content())
            if result['challenge_detected']:
                result['status'] = 'access_challenge'
            visible = page.locator('body').inner_text()
            # Login forms can contain personal input; keep diagnostic text only for
            # the credential-free target pages and never input element values.
            (output/(source+'-browser.txt')).write_text(visible[:80_000],encoding='utf-8')
            page.screenshot(path=str(output/(source+'-browser.png')),full_page=False)
        except Exception:
            pass
        context.close()
    result['seconds'] = round(time.monotonic()-started,2)
    return result

def probe_api(config):
    key = os.environ.get('SCOPUS_API_KEY')
    headers = {'Accept':'application/json'}
    if key:
        headers['X-ELS-APIKey'] = key
    if os.environ.get('SCOPUS_INST_TOKEN'):
        headers['X-ELS-Insttoken'] = os.environ['SCOPUS_INST_TOKEN']
    result = {'transport':'official_api','key_configured':bool(key),'status':'unavailable'}
    try:
        status,_,body = fetch('https://api.elsevier.com/content/author/author_id/'+config['scopusId'],headers)
        result['http_status'] = status
        data = json.loads(body)
        if status != 200:
            error = data.get('service-error',{}).get('status',{})
            result.update(status='needs_key' if not key else 'access_denied',
                          reason=error.get('statusCode','API request rejected'))
        else:
            entries = data.get('author-retrieval-response',{})
            entry = entries[0] if isinstance(entries,list) else entries
            core = entry.get('coredata',{})
            metrics = {k:int(v) for k,v in {
                'citations':core.get('citation-count'), 'documents':core.get('document-count'),
                'h_index':entry.get('h-index')}.items() if v is not None}
            if set(metrics) != {'citations','documents','h_index'}:
                result.update(status='needs_key' if not key else 'insufficient_entitlement',
                              reason='Response omitted citation/document/h-index indicators; an author identifier alone is not a successful retrieval')
            else:
                identifier = core.get('dc:identifier','')
                if identifier != 'AUTHOR_ID:'+config['scopusId']:
                    raise ValueError('API response is not the expected author')
                result.update(status='ok',data={'metrics':metrics})
    except Exception as error:
        result['reason'] = str(error)[:250]
    return result

def probe_scopus_search(config):
    """Test the official document-search route separately from author metrics."""
    headers = {'Accept':'application/json'}
    key = os.environ.get('SCOPUS_API_KEY')
    if key:
        headers['X-ELS-APIKey'] = key
    if os.environ.get('SCOPUS_INST_TOKEN'):
        headers['X-ELS-Insttoken'] = os.environ['SCOPUS_INST_TOKEN']
    result = {'transport':'official_api','key_configured':bool(key),'status':'unavailable'}
    records, start = [], 0
    try:
        while start < 1000:
            query = urlencode({'query':'AU-ID('+config['scopusId']+')','view':'STANDARD','count':25,'start':start})
            status,_,body = fetch('https://api.elsevier.com/content/search/scopus?'+query,headers)
            result['http_status'] = status
            data = json.loads(body)
            search = data.get('search-results',{})
            if status != 200 or 'opensearch:totalResults' not in search:
                result.update(status='needs_key' if not key else 'access_denied',
                              reason='Document search did not return results with a verified total')
                return result
            total = int(search['opensearch:totalResults'])
            entries = search.get('entry',[])
            if total < 1:
                raise ValueError('Empty Scopus result for an established author; not accepting this as a replacement')
            for entry in entries:
                eid = entry.get('eid')
                if not eid or not entry.get('dc:title'):
                    raise ValueError('Incomplete publication metadata')
                records.append({'eid':eid,'title':entry['dc:title'],
                    'doi':entry.get('prism:doi'),'venue':entry.get('prism:publicationName'),
                    'cover_date':entry.get('prism:coverDate'),
                    'type':entry.get('subtypeDescription'),'citations':entry.get('citedby-count'),
                    'scopus_url':'https://www.scopus.com/pages/publications/'+eid.removeprefix('2-s2.0-')})
            start += len(entries)
            if start >= total:
                if len({r['eid'] for r in records}) != total:
                    raise ValueError('Duplicate or missing Scopus document identifiers')
                result.update(status='ok',complete=True,data={'records':records,'indexed_documents':total})
                return result
            if not entries:
                raise ValueError('Scopus pagination stopped before the total was reached')
            time.sleep(2)
        raise ValueError('Scopus pagination cap reached')
    except Exception as error:
        result['reason'] = str(error)[:250]
    return result

def write_report(report, output):
    (output/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    lines = ['# Live retrieval experiment', '', 'Website publishing is disabled.', '',
             f'Checked: {report["checked_at"]}', f'Environment: {report["environment"]}', '',
             '| Source | Transport | Result | HTTP | Extracted data |', '|---|---|---|---|---|']
    notes = []
    for source, attempts in report['sources'].items():
        for attempt in attempts:
            data = attempt.get('data',{})
            extracted = []
            if data.get('records'):
                extracted.append(str(len(data['records']))+' publications')
            if data.get('metrics'):
                extracted.append(', '.join(f'{k}: {v}' for k,v in data['metrics'].items()))
            if data.get('years'):
                extracted.append(str(len(data['years']))+' years of quartiles')
            lines.append(f'| {source} | {attempt["transport"]} | {attempt["status"]} | {attempt.get("http_status","—")} | {"; ".join(extracted) or "—"} |')
            if attempt.get('reason'):
                notes.append(f'**{source} / {attempt["transport"]}:** '+attempt['reason'].replace('\n',' '))
    lines.extend(['',*notes])
    text = '\n'.join(lines)+'\n'
    (output/'report.md').write_text(text,encoding='utf-8')
    if os.environ.get('GITHUB_STEP_SUMMARY'):
        with open(os.environ['GITHUB_STEP_SUMMARY'],'a',encoding='utf-8') as stream:
            stream.write(text)
    print(text)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--browser',action='store_true',help='Try ordinary Chromium for unsuccessful HTTP sources')
    parser.add_argument('--output',type=Path,default=Path('results'))
    args = parser.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    config = json.loads((Path(__file__).resolve().parents[1]/'config.json').read_text(encoding='utf-8'))
    urls = {
        'scholar':'https://scholar.google.com/citations?'+urlencode({'user':config['scholarId'],'hl':'en','cstart':0,'pagesize':100}),
        'scopus':'https://www.scopus.com/authid/detail.uri?authorId='+config['scopusId'],
        'scimago':config['journals'][0]['url'],
    }
    report = {'checked_at':datetime.now(timezone.utc).isoformat(),
              'environment':'GitHub Actions' if os.environ.get('GITHUB_ACTIONS') else 'local',
              'github_run_id':os.environ.get('GITHUB_RUN_ID'),'sources':{}}
    for source,url in urls.items():
        report['sources'][source] = [attempt_http(source,url,config)]
        print(source,report['sources'][source][0]['status'],flush=True)
    report['sources']['scopus_api'] = [probe_api(config)]
    report['sources']['scopus_search_api'] = [probe_scopus_search(config)]
    if args.browser:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            browser = pw.chromium.launch(headless=True)
            for source,url in urls.items():
                if report['sources'][source][0]['status'] != 'ok':
                    attempt = attempt_browser(browser,source,url,config,args.output)
                    report['sources'][source].append(attempt)
                    print(source,'chromium',attempt['status'],flush=True)
            browser.close()
    write_report(report,args.output)

if __name__ == '__main__':
    main()
