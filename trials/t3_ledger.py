# T3 来源账本：trafilatura 重新抓取原文 → 抽正文 → 哈希 → 逐条核对引文
import json, re, hashlib, time, datetime, pathlib
import trafilatura, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
data = json.loads((ROOT/'samples/teardown-data.json').read_text())
srcdir = ROOT/'sources'
def norm(s): return re.sub(r'\s+', ' ', s.replace('\u2019', "'").replace('\u201c','"').replace('\u201d','"')).strip().lower()
# 收集引文
quotes = []
for key, r in data['records'].items():
    for grp in ('steps', 'branch', 'voice', 'exc'):
        for x in (r.get(grp) or []):
            if x.get('src') and x.get('q'): quotes.append((key, grp, x['src'], x['q']))
for g in data['regs']: quotes.append(('regs', g['id'], g['src'], g['q']))
srcs = sorted({q[2] for q in quotes})
ledger, out = {}, {'sources': {}, 'quotes': []}
for k in srcs:
    f = srcdir/f'{k}.md'
    head = f.read_text().split('\n', 1)[0]
    url = re.search(r'<!-- (\S+) \|', head).group(1)
    saved = norm(f.read_text())
    t0 = time.time(); fresh = None; err = ''
    try:
        # trafilatura.fetch_url 在本机返回空（见 t3_out 的 note），改为 curl 抓到 sources/html/ 再交给 trafilatura.extract
        hp = srcdir/'html'/f'{k}.html'
        html = hp.read_text(errors='ignore') if hp.exists() and hp.stat().st_size > 2000 else None
        if html:
            fresh = trafilatura.extract(html, include_tables=True, favor_recall=True) or ''
        else: err = 'curl 未取到正文（HTTP 403 或过小）'
    except Exception as e: err = str(e)[:120]
    ft = norm(fresh) if fresh else ''
    # 第二层：trafilatura.baseline；第三层：去标签后的整页文本（含提示框、脚注、内嵌 JSON）
    bt = norm(trafilatura.baseline(html)[1]) if html else ''
    ht = norm(re.sub(r'<[^>]+>', ' ', html)) if html else ''
    ledger[k] = dict(url=url, saved_access=re.search(r'访问 ([^（]+)', head).group(1), saved_sha256=hashlib.sha256(saved.encode()).hexdigest()[:16],
                     fresh_ok=bool(fresh), fresh_chars=len(fresh or ''), fresh_sha256=hashlib.sha256(ft.encode()).hexdigest()[:16] if fresh else None,
                     fresh_at=datetime.datetime.now().strftime('%Y-%m-%d %H:%M'), fetch_sec=round(time.time()-t0, 2), err=err)
    out['sources'][k] = dict(saved=saved, fresh=ft, base=bt, html=ht)
res = []
for key, grp, k, q in quotes:
    nq = norm(q)
    res.append(dict(rec=key, grp=grp, src=k, q=q[:80], in_saved=nq in out['sources'][k]['saved'], in_fresh=(nq in out['sources'][k]['fresh']) if ledger[k]['fresh_ok'] else None,
                    in_baseline=(nq in out['sources'][k]['base']) if ledger[k]['fresh_ok'] else None, in_html=(nq in out['sources'][k]['html']) if ledger[k]['fresh_ok'] else None))
summary = dict(note='trafilatura.fetch_url 在本机 4 次调用均返回 None；改用 curl -L 抓 HTML 后用 trafilatura.extract 抽正文', sources=len(srcs), fresh_ok=sum(v['fresh_ok'] for v in ledger.values()), quotes=len(res),
               in_saved=sum(r['in_saved'] for r in res), in_fresh=sum(1 for r in res if r['in_fresh']), fresh_checked=sum(1 for r in res if r['in_fresh'] is not None),
               in_baseline=sum(1 for r in res if r['in_baseline']), in_any_fresh=sum(1 for r in res if r['in_fresh'] or r['in_baseline'] or r['in_html']), in_html=sum(1 for r in res if r['in_html']), lost_by_extract=sorted({r['q'] for r in res if r['in_fresh'] is False}), lost_by_extract_but_in_html=sum(1 for r in res if r['in_fresh'] is False and r['in_html']), missing_saved=[r for r in res if not r['in_saved']], not_found_anywhere_fresh=[r for r in res if r['in_html'] is False])
(ROOT/'trials/t3_out.json').write_text(json.dumps(dict(summary=summary, ledger=ledger), ensure_ascii=False, indent=1))
(ROOT/'samples/source-ledger.json').write_text(json.dumps(dict(ledger=ledger, quotes=res), ensure_ascii=False, indent=1))
print(json.dumps(summary, ensure_ascii=False)[:3000])
for k, v in ledger.items(): print(k, v['fresh_ok'], v['fresh_chars'], v['fetch_sec'], v['err'])
