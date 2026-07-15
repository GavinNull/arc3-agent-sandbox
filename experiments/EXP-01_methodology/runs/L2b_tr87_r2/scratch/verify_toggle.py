import json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent / 'rules'))
from toggle import predict_toggle, mask

lines = [json.loads(l) for l in open(Path(__file__).parent / 'log.jsonl')]
fails = 0
checked = 0
for l in lines:
    if l['action'] not in ('ACTION1', 'ACTION2') or not l.get('before_hash'):
        continue
    before = json.load(open(Path(__file__).parent / 'states' / f"{l['before_hash']}.json"))
    after = json.load(open(Path(__file__).parent / 'states' / f"{l['after_hash']}.json"))
    try:
        pred = predict_toggle(before, l['action'])
    except ValueError as e:
        print('SKIP unknown pattern', l['action'], l['before_hash'], e)
        continue
    m = mask(before)
    bad = [(r, c, pred[r][c], after[r][c]) for r, c in m if pred[r][c] != after[r][c]]
    checked += 1
    if bad:
        fails += 1
        print('FAIL', l['action'], l['before_hash'], bad[:10])
print(f'checked={checked} fails={fails}')
