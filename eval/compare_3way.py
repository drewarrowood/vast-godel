import json, re, math, statistics, time
from pathlib import Path
R = Path('eval/results')
runs = {'local_g': 'local_g_eval.json', 'vast_g_low': 'vast_g_eval.json', 'vast_g_xhigh': 'vast_g_xhigh_eval.json'}
D = {k: json.loads((R / v).read_text()) for k, v in runs.items()}
SUITES = list(D['vast_g_low']['suites'].keys())
def sign_p(w, l):
    n = w + l
    if n == 0: return None
    k = min(w, l)
    return round(min(1.0, 2 * sum(math.comb(n, i) for i in range(k + 1)) / 2 ** n), 5)
def items(d): return {it['id']: (s, it) for s, sv in d['suites'].items() for it in sv['items']}
I = {k: items(d) for k, d in D.items()}
def ged(it):
    m = re.search(r'<(gedanken|think)>(.*?)</\1>', it['response'], re.S)
    return len(m.group(2).strip()) if m else None
summary = {}
for k, d in D.items():
    its = [it for _, it in I[k].values()]
    g = [ged(it) for it in its]
    gk = [x for x in g if x is not None]
    rs = [len(it.get('reasoning') or '') for it in its]
    ct = [it['completion_tokens'] for it in its if it.get('completion_tokens')]
    fr = {}
    for it in its:
        fr[str(it.get('finish_reason'))] = fr.get(str(it.get('finish_reason')), 0) + 1
    summary[k] = {
        'label': d.get('label'), 'file': 'eval/results/' + runs[k],
        'overall': d['overall'], 'wall_clock_s': d.get('wall_clock_s'), 'lean_version': d.get('lean_version'),
        'suites': {s: {kk: d['suites'][s][kk] for kk in ('n', 'passed', 'pass_rate', 'mean_score', 'mean_latency_s', 'mean_tok_per_s')} for s in SUITES},
        'gedanken_chars_mean': round(statistics.mean(gk)) if gk else None,
        'gedanken_chars_median': round(statistics.median(gk)) if gk else None,
        'gedanken_missing_or_unclosed': sum(x is None for x in g),
        'reasoning_field_chars_mean': round(statistics.mean(rs)) if any(rs) else None,
        'reasoning_field_chars_median': round(statistics.median(rs)) if any(rs) else None,
        'completion_tokens_mean': round(statistics.mean(ct)) if ct else None,
        'completion_tokens_median': round(statistics.median(ct)) if ct else None,
        'completion_tokens_max': max(ct) if ct else None,
        'finish_reason_counts': fr if k == 'vast_g_xhigh' else 'not recorded for this run',
    }
def paired(a, b):
    out = {}
    tot = {'a_wins': 0, 'b_wins': 0, 'ties': 0}
    for s in SUITES:
        w = l = t = 0
        for pid, (ss, it) in I[a].items():
            if ss != s: continue
            x = it['grade'].get('score') or 0.0
            y = I[b][pid][1]['grade'].get('score') or 0.0
            if x > y: w += 1
            elif y > x: l += 1
            else: t += 1
        out[s] = {'a_wins': w, 'b_wins': l, 'ties': t, 'sign_test_p': sign_p(w, l)}
        tot['a_wins'] += w; tot['b_wins'] += l; tot['ties'] += t
    tot['sign_test_p'] = sign_p(tot['a_wins'], tot['b_wins'])
    return {'a': a, 'b': b, 'per_suite': out, 'total': tot}
pairs = {'xhigh_vs_low': paired('vast_g_xhigh', 'vast_g_low'), 'xhigh_vs_local': paired('vast_g_xhigh', 'local_g'), 'low_vs_local': paired('vast_g_low', 'local_g')}
probes = []
for pid, (s, it) in I['vast_g_low'].items():
    row = {'suite': s, 'id': pid, 'prompt': it['prompt']}
    for k in D:
        row[k + '_score'] = I[k][pid][1]['grade'].get('score')
        row[k + '_passed'] = I[k][pid][1]['grade'].get('passed')
        row[k + '_response'] = I[k][pid][1]['response']
    x, y = row['vast_g_xhigh_score'] or 0, row['vast_g_low_score'] or 0
    row['xhigh_vs_low'] = 'xhigh' if x > y else ('low' if y > x else 'tie')
    row['vast_g_xhigh_finish_reason'] = I['vast_g_xhigh'][pid][1].get('finish_reason')
    probes.append(row)
flips = {'xhigh_better': [p['id'] for p in probes if p['xhigh_vs_low'] == 'xhigh'], 'low_better': [p['id'] for p in probes if p['xhigh_vs_low'] == 'low'],
         'pass_gained': [p['id'] for p in probes if p['vast_g_xhigh_passed'] and not p['vast_g_low_passed']],
         'pass_lost': [p['id'] for p in probes if p['vast_g_low_passed'] and not p['vast_g_xhigh_passed']]}
out = {'schema': 'vast-godel.comparison3.v1', 'generated_at_local': time.strftime('%Y-%m-%d %H:%M:%S %Z'), 'runs': summary, 'paired': pairs, 'flips_xhigh_vs_low': flips, 'probes': probes,
       'note': 'Paired comparison by per-probe score, as in comparison.json. Vast-G (low) ran Q5_K_M on a Quadro RTX 8000; Vast-G (xhigh) ran Q4_K_M on an RTX 5090; Local-G is the local 8B on CPU.'}
(R / 'comparison_3way.json').write_text(json.dumps(out, ensure_ascii=False, indent=2) + '\n')
print(json.dumps({'runs': summary, 'paired': {k: v['total'] for k, v in pairs.items()}, 'paired_suites': {k: v['per_suite'] for k, v in pairs.items()}, 'flips': flips}, indent=1, ensure_ascii=False))
