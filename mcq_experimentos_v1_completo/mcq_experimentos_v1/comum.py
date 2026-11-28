from pathlib import Path
import csv, hashlib, json, platform, sys
import numpy as np
import matplotlib

BASE = Path(__file__).resolve().parent
DATASET = BASE / 'dados/corpus_experimental_v1.0.csv'
SAIDA = BASE / 'resultados'
HASH = 'b3859e72f7b060ca531a45a2dbdc95160f28e2b908bbefe260bf952479489fc9'
SEED = 20261127

def csv_out(path, rows):
    rows = list(rows)
    if not rows: raise ValueError('Sem registros')
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def json_out(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')

def verificar_hash(path):
    h = hashlib.sha256(path.read_bytes()).hexdigest()
    if h != HASH: raise ValueError(f'CSV diverge da versão congelada: {h}')
    return h

def ambiente():
    import os
    cpu = platform.processor()
    try:
        cpu = next(x.split(':',1)[1].strip() for x in Path('/proc/cpuinfo').read_text().splitlines() if x.startswith('model name'))
    except (OSError, StopIteration): pass
    return dict(python=sys.version, sistema=platform.platform(), cpu=cpu, cpus_logicas=os.cpu_count(), numpy=np.__version__, matplotlib=matplotlib.__version__, seed=SEED)
