import openpyxl, urllib.request, ssl, json, time, re

ctx = ssl.create_default_context(); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
wb = openpyxl.load_workbook('analysis/out/refs_P1.xlsx', data_only=True)
ws = wb['参考文献核验']
rows = list(ws.iter_rows(values_only=True))
hdr = rows[0]
# columns: 0序号 1文中引用格式 2作者 3年份 4标题 5期刊 6卷(期)页码 7DOI 8备注自动 9用户网上核验
def norm(s):
    if s is None: return ''
    return re.sub(r'[^a-z0-9]', '', str(s).lower())

def crossref(doi):
    url = 'https://api.crossref.org/works/' + urllib.parse.quote(doi)
    req = urllib.request.Request(url, headers={'User-Agent':'ref-check/1.0 (mailto:test@example.com)'})
    try:
        r = urllib.request.urlopen(req, timeout=25, context=ctx)
        return json.loads(r.read())['message']
    except Exception as e:
        return {'_error': repr(e)[:120]}

import urllib.parse
results = []
for r in rows[1:]:
    if r[0] is None: continue
    num, cite, auth, yr, title, jour, volpg, doi, note, userchk = r[:10]
    if not doi:
        results.append((num, 'NO-DOI', None, 'skip'))
        continue
    if doi.startswith('10.11999') or doi.startswith('10.11947') or doi.startswith('10.3778') or doi.startswith('10.11772') or doi.startswith('10.19734'):
        results.append((num, 'CHINESE-DOI', doi, 'manual'))
        continue
    m = crossref(doi)
    if '_error' in m:
        results.append((num, 'XREF-FAIL', doi, m['_error']))
        time.sleep(0.3); continue
    ct = m.get('container-title', [''])[0]
    vt = m.get('volume', '')
    pg = m.get('page', '')
    iss = m.get('issue', '')
    yrc = ''
    if 'published' in m and m['published'].get('date-parts'):
        yrc = str(m['published']['date-parts'][0][0])
    elif 'published-print' in m and m['published-print'].get('date-parts'):
        yrc = str(m['published-print']['date-parts'][0][0])
    title_c = ' '.join(m.get('title', [''])[0].split())
    match_t = norm(title_c) == norm(title)
    results.append((num, 'OK', doi, {
        'x_title': title_c[:90], 'x_year': yrc, 'x_journal': ct, 'x_vol': vt, 'x_iss': iss, 'x_page': pg,
        'our_title': (title or '')[:90], 'our_year': yr, 'our_journal': jour, 'our_volpg': volpg,
        'title_match': match_t, 'year_match': str(yr)==yrc }))
    time.sleep(0.4)

for num, status, doi, info in results:
    if status == 'OK':
        print(f"[{num}] XREF-OK")
        print(f"    CrossRef: {info['x_title']} | {info['x_year']} | {info['x_journal']} {info['x_vol']}({info['x_iss']}):{info['x_page']}")
        print(f"    OURS    : {info['our_title']} | {info['our_year']} | {info['our_journal']} {info['our_volpg']}")
        flag = []
        if not info['title_match']: flag.append('TITLE-MISMATCH')
        if not info['year_match']: flag.append(f"YEAR {info['our_year']}->{info['x_year']}")
        print(f"    FLAG: {flag if flag else 'OK'}")
    else:
        print(f"[{num}] {status}  {doi}  {info if status!='manual' else ''}")
