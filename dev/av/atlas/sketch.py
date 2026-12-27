"""Two offline layouts for the same masked gallery. Local studies only."""
from pathlib import Path
import json
import sys

output = Path(sys.argv[1])
base = Path('docs/data/av').resolve()
rows = json.loads((base / '76a/verdicts.json').read_text())['cars']
items = {r['id']: r for r in rows}
series = ['저속', '부분 부하', '전가속', '타력·재가속', '통과']
angle = ['앞 ¾', '뒤 ¾', '낮 추적', '심야 추적', '옆']
order = sorted(items, key=lambda k: items[k]['samples']['visual'][4]['sha256'])


def img(model, pos):
  url = (base / items[model]['samples']['visual'][pos]['path']).as_uri()
  return f'<img alt="" src="{url}">'


def heading(pos):
  return f'{angle[pos//2]}　×　{series[pos//2]} {pos%2+1}'


def badge(model, pos):
  answer = items[model]['paired'][pos]
  return '일치' if answer == model else '모름' if answer == '?' else '불일치'


def bench(a, b, pos):
  body = '<header>DRIVE　/　18 <strong>혼동 상대</strong></header>'
  body += '<h1>'+heading(pos)+'</h1><main>'
  for car, name in [(a,'대상'),(b,'상대')]:
    thumbs = ''.join(img(car, i*2+pos%2) for i in range(5))
    body += (f'<article><b>{name}</b>{img(car,pos)}'
             f'<aside>{thumbs}</aside><footer>▶　3초<span>{badge(car,pos)}</span></footer></article>')
  return body+'</main>', """
    body{background:#131b25;color:white;padding:42px}
    header,footer{display:flex;justify-content:space-between;align-items:center}
    header{font-size:21px;color:#8bf7cd;border-bottom:1px solid #536773;padding-bottom:21px}
    h1{font-size:42px;letter-spacing:-1px;margin:33px 0}
    main{display:grid;grid-template-columns:1fr 1fr;gap:16px}
    article{background:#1f2d3c;padding:22px}
    b,footer{display:block;font-size:21px;padding:0 0 20px}
    article>img{height:368px}
    aside{display:flex;gap:6px;margin:14px 0 21px}
    aside img{width:19.23%;height:71px}
    footer{display:flex;color:#f1d473;padding:0} span{color:#fff}
  """


def field(a, b, pos):
  body = f'<header>조건별 비교 <strong>{heading(pos)}</strong></header><main>'
  for car in order:
    name = '대상' if car == a else '상대' if car == b else '　'
    body += (f'<article class="{"marked" if car in (a,b) else ""}">'
             f'{img(car,pos)}<footer>▶　{name}<b>{badge(car,pos)}</b></footer></article>')
  return body+'</main>', """
    body{background:#e6e8ed;color:#141924;padding:38px 42px}
    header{display:flex;justify-content:space-between;font-size:32px;margin-bottom:32px}
    strong{font-size:27px}
    main{display:grid;grid-template-columns:repeat(6,1fr);gap:15px 11px}
    article{padding:6px 8px;background:white;border:3px solid transparent}
    article img{height:158px}
    article.marked{border-color:#067068;background:#093f39;color:#fff}
    footer{padding:14px 4px 8px;font-size:17px}b{float:right}
  """


def save(where, html, style):
  where.parent.mkdir(parents=True, exist_ok=True)
  where.write_text('<!doctype html><meta charset="utf-8"><style>'
    '*{box-sizing:border-box}body{margin:0;font:700 18px system-ui}'
    'img{width:100%;object-fit:contain;display:block;background:#fff}'
    +style+'</style>'+html)


for label, model, pos in [('nose','awd_hatch',1), ('edge','gt2',9)]:
  peer = items[model]['samples']['sound'][pos]['answer']
  for layout in (bench,field):
    save(output/layout.__name__/(label+'.html'), *layout(model,peer,pos))
