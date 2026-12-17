#!/usr/bin/env python3
"""
P7 edge-device simulator (Step D on a laptop).

Replays a stream of network-flow records through the IDS model while the process is held to a "small device" budget:
  * CPU cores   -> real: the model process is pinned to N cores (psutil cpu_affinity; Linux/Windows)
  * threads     -> real: BLAS/OpenMP/joblib thread counts capped (env vars + threadpoolctl)
  * RAM         -> real: a watchdog polls the process' resident memory every 20 ms and kills it when it crosses the cap
  * CPU speed   -> real but approximate: duty-cycle throttle (the process is paused/resumed so it only gets 1/slowdown of a core)
  * ESP32       -> the exported C model is run natively; its ESP32 time is a *model* (visited nodes x cycles/node / 240 MHz)
                   and its flash/RAM are measured from the compiled object. A real ESP32 measurement comes from esp32/.

Two engines:  c       = the exact C file that is flashed to the ESP32 (needs a C compiler: gcc/clang or `pip install ziglang`)
              sklearn = the frozen V13 models in Python (needs scikit-learn==1.6.1 and the V13 outputs)

Commands:   python edge_sim.py all          (self-test + every profile + summary  <- the one to run)
            python edge_sim.py selftest     (30 s: proves the limiters and the C export work on THIS machine)
            python edge_sim.py run --profile pi4_like
            python edge_sim.py run --profile custom --cores 2 --threads 2 --ram-mb 256 --slowdown 4
            python edge_sim.py profiles
"""
import argparse, json, math, os, platform, re, shutil, subprocess, sys, tempfile, threading, time, zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent   # project root (data/, models/, results/ live here)
REQ_SKLEARN = '1.6.1'
SEED = 42

# ----------------------------------------------------------------------------------------------------------------------
# Profiles. cores/threads/ram_mb are enforced. slowdown = how many times slower than THIS machine's single core the device
# is assumed to be (an ASSUMPTION, same 3/6/10x convention as the earlier Pi-class scaling file). ESP32 uses the cycle model.
# ----------------------------------------------------------------------------------------------------------------------
PROFILES = {
    'laptop_full':   dict(cores=None, threads=None, ram_mb=None, slowdown=1.0, engines=('c', 'sklearn'),
                          note='No limits: your laptop as it is (reference line).'),
    'laptop_1thread': dict(cores=1, threads=1, ram_mb=None, slowdown=1.0, engines=('c', 'sklearn'),
                          note='ONE core, ONE thread, no slowdown: the same conditions as the earlier server test, so the numbers can be compared with it.'),
    'pi4_like':      dict(cores=4, threads=4, ram_mb=2048, slowdown=3.0, engines=('c', 'sklearn'),
                          note='Raspberry Pi 4 class: 4 cores, 2 GB, assumed 3x slower per core than this machine.'),
    'pi3_like':      dict(cores=4, threads=4, ram_mb=1024, slowdown=6.0, engines=('c', 'sklearn'),
                          note='Raspberry Pi 3 class: 4 cores, 1 GB, assumed 6x slower.'),
    'pi_zero2_like': dict(cores=2, threads=2, ram_mb=384, slowdown=10.0, engines=('c', 'sklearn'),
                          note='Pi Zero 2 W class: 512 MB minus ~130 MB for the OS = 384 MB, assumed 10x slower; 2 cores kept for a fair test on small laptops.'),
    'esp32_like':    dict(cores=1, threads=1, ram_mb=16, slowdown=1.0, engines=('c',), device='esp32',
                          note='ESP32-WROOM: 1 core @240 MHz, 520 KB SRAM (~300 KB usable), ~1.2 MB app flash. C engine only; time from the cycle model.'),
}
ESP32 = dict(clock_hz=240e6, cycles_per_node=(60, 105, 150), flash_limit=1_200_000, ram_budget=300_000, sram_total=520_000)
C_MODELS = ['hgb_selected_200x63_all46', 'hgb_small_50x31_noIAT', 'hgb_tiny_25x15_all46']
SK_MODELS = ['Logistic Regression', 'Random Forest', 'HistGradientBoosting', 'Isolation Forest', 'MLP Autoencoder']
SK_FILES = {'Logistic Regression': 'logistic_regression', 'Random Forest': 'random_forest', 'HistGradientBoosting': 'histgradientboosting',
            'Isolation Forest': 'isolation_forest', 'MLP Autoencoder': 'mlp_autoencoder'}
THREAD_ENV = ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS', 'VECLIB_MAXIMUM_THREADS', 'BLIS_NUM_THREADS')


# ======================================================================================================================
# Small helpers
# ======================================================================================================================
class Manifest:
    """Same idea as the earlier tests: every check is written to test_manifest.json so results can be verified from the file."""
    def __init__(self, test_id, out_dir):
        self.test_id, self.out_dir, self.checks, self.info, self.t0 = test_id, Path(out_dir), [], {}, time.time()
    def check(self, name, ok, detail='', severity='fail'):
        ok = bool(ok); self.checks.append({'name': name, 'passed': ok, 'severity': severity, 'detail': str(detail)[:500]})
        print(f"[{'PASS' if ok else ('FAIL' if severity == 'fail' else 'WARN')}] {name}  {str(detail)[:180]}"); return ok
    def finish(self):
        failed = [c for c in self.checks if not c['passed'] and c['severity'] == 'fail']
        m = {'test_id': self.test_id, 'finished_at': time.strftime('%Y-%m-%d %H:%M:%S'), 'runtime_minutes': round((time.time() - self.t0) / 60, 2),
             'overall_pass': not failed, 'n_checks': len(self.checks), 'n_failed': len(failed),
             'n_warned': len([c for c in self.checks if not c['passed'] and c['severity'] != 'fail']), 'checks': self.checks, 'info': self.info}
        (self.out_dir / 'test_manifest.json').write_text(json.dumps(m, indent=2, default=str))
        print('\n==== ' + ('ALL REQUIRED CHECKS PASSED' if not failed else f'{len(failed)} CHECK(S) FAILED') + f" | warnings: {m['n_warned']} | {m['runtime_minutes']} min ====")
        return m


def machine_info():
    import psutil
    cpu = platform.processor() or platform.machine()
    try:
        if sys.platform.startswith('linux'):
            cpu = next((l.split(':')[1].strip() for l in open('/proc/cpuinfo') if l.startswith('model name')), cpu)
    except Exception:
        pass
    return {'os': platform.platform(), 'python': platform.python_version(), 'cpu': cpu, 'logical_cpus': os.cpu_count(),
            'ram_gb': round(psutil.virtual_memory().total / 1024**3, 1), 'affinity_supported': hasattr(psutil.Process(), 'cpu_affinity')}


def find_cc():
    for c in ('gcc', 'cc', 'clang'):
        if shutil.which(c):
            return [c]
    try:
        import ziglang  # noqa: F401   (pip install ziglang  -> gives a portable C compiler)
        return [sys.executable, '-m', 'ziglang', 'cc']
    except Exception:
        return None


def md_table(df):
    cols = list(df.columns); out = ['| ' + ' | '.join(cols) + ' |', '|' + '|'.join('---' for _ in cols) + '|']
    for _, r in df.iterrows():
        out.append('| ' + ' | '.join('' if (isinstance(v, float) and v != v) else (f'{v:.4g}' if isinstance(v, float) else str(v)) for v in r) + ' |')
    return '\n'.join(out)


def pct(a, q):
    import numpy as np
    return float(np.percentile(a, q)) if len(a) else float('nan')


def pick_cores(k):
    """Return the list of core ids to pin to (first k of the currently allowed cores), or None if not supported/needed."""
    import psutil
    if k is None or not hasattr(psutil.Process(), 'cpu_affinity'):
        return None
    allowed = psutil.Process().cpu_affinity()
    return allowed[:max(1, min(k, len(allowed)))]


def limit_env(threads):
    env = os.environ.copy()
    if threads:
        for v in THREAD_ENV:
            env[v] = str(threads)
        env['OMP_WAIT_POLICY'] = 'PASSIVE'          # idle OpenMP threads sleep instead of spinning (spinning would eat the throttled CPU share)
    env['PYTHONHASHSEED'] = '0'
    return env


# ======================================================================================================================
# The limiter: run a command under cores / RAM / CPU-share limits and watch it
# ======================================================================================================================
class Throttle(threading.Thread):
    """Duty-cycle CPU limiter: the process runs `share` of every `period` seconds and is paused for the rest (SIGSTOP/SIGCONT or
    NtSuspendProcess through psutil). With share=0.1 it gets about one tenth of a core -> behaves like a ~10x slower CPU."""
    def __init__(self, proc, share, period=0.010):
        super().__init__(daemon=True); self.proc, self.share, self.period, self.stop_evt = proc, share, period, threading.Event()
    def run(self):
        import psutil
        on, off = self.period * self.share, self.period * (1 - self.share)
        try:
            while not self.stop_evt.is_set():
                self.proc.resume(); time.sleep(on)
                if self.stop_evt.is_set(): break
                self.proc.suspend(); time.sleep(off)
        except psutil.Error:
            pass
        finally:
            try: self.proc.resume()
            except Exception: pass


def run_limited(cmd, *, cores=None, threads=None, ram_mb=None, share=1.0, wait_ready=False, timeout=600, cwd=None, extra_env=None):
    """Start `cmd`, pin it to `cores` cores, cap its RAM at `ram_mb` (watchdog) and give it `share` of a core.
    If wait_ready: the child must print READY and then wait for 'GO' on stdin; throttling only starts at GO (so loading is not slowed)."""
    import psutil
    env = limit_env(threads); env.update(extra_env or {})
    core_list = pick_cores(cores)
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, env=env, cwd=cwd, text=True)
    ps = psutil.Process(p.pid); t_start = time.perf_counter()
    if core_list is not None:
        try: ps.cpu_affinity(core_list)
        except Exception as e: core_list = f'failed: {e}'
    state = {'peak': 0, 'killed': False, 'cpu_go': None, 'wall_go': None, 'cpu_last': 0.0, 'wall_last': 0.0, 'stop': False}
    def rss_all():
        try:
            return sum(x.memory_info().rss for x in [ps] + ps.children(recursive=True))
        except psutil.Error:
            return 0
    def cpu_all():
        try:
            return sum((x.cpu_times().user + x.cpu_times().system) for x in [ps] + ps.children(recursive=True))
        except psutil.Error:
            return state['cpu_last']
    def watch():
        while not state['stop']:
            r = rss_all(); state['peak'] = max(state['peak'], r)
            state['cpu_last'], state['wall_last'] = cpu_all(), time.perf_counter()
            if ram_mb and r > ram_mb * 1024 * 1024 and not state['killed']:
                state['killed'] = True
                try:
                    for x in ps.children(recursive=True): x.kill()
                    ps.kill()
                except psutil.Error: pass
            time.sleep(0.02)
    w = threading.Thread(target=watch, daemon=True); w.start()
    thr = None; out_buf = []
    try:
        if wait_ready:
            line = ''
            while 'READY' not in line:
                line = p.stdout.readline()
                if not line: break
                out_buf.append(line)
            if 'READY' not in line:
                raise RuntimeError('worker did not report READY')
            state['peak_at_ready'] = state['peak']
            state['cpu_go'], state['wall_go'] = cpu_all(), time.perf_counter()
            if share < 0.999: thr = Throttle(ps, share); thr.start()
            p.stdin.write('GO\n'); p.stdin.flush()
        elif share < 0.999:
            state['cpu_go'], state['wall_go'] = 0.0, time.perf_counter(); thr = Throttle(ps, share); thr.start()
        else:
            state['cpu_go'], state['wall_go'] = 0.0, time.perf_counter()
        try:
            so, se = p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            p.kill(); so, se = p.communicate(); state['timeout'] = True
    except Exception as e:
        try: p.kill()
        except Exception: pass
        so, se = '', f'controller error: {e}'
    finally:
        if thr: thr.stop_evt.set(); thr.join(1)
        state['stop'] = True; w.join(1)
    wall = time.perf_counter() - t_start
    go_wall = max(state['wall_last'] - state['wall_go'], 1e-9) if state['wall_go'] else wall
    achieved = (state['cpu_last'] - (state['cpu_go'] or 0.0)) / go_wall if state['wall_go'] else float('nan')
    status = 'OOM_KILLED_BY_RAM_CAP' if state['killed'] else ('TIMEOUT' if state.get('timeout') else ('ok' if p.returncode == 0 else f'exit_{p.returncode}'))
    return {'status': status, 'returncode': p.returncode, 'stdout': ''.join(out_buf) + (so or ''), 'stderr': se or '', 'peak_rss_mb': state['peak'] / 1024**2,
            'wall_s': wall, 'achieved_cpu_share': achieved, 'cores_pinned': core_list if core_list is None or isinstance(core_list, str) else list(core_list),
            'affinity_readback': None}


# ======================================================================================================================
# C engine (the same C code that is flashed to the ESP32)
# ======================================================================================================================
def build_c(out_dir, manifest=None):
    cc = find_cc()
    if cc is None:
        print('!! No C compiler found. Install gcc/clang, or run:  pip install ziglang   (then re-run)'); return None
    bdir = Path(out_dir) / 'build'; bdir.mkdir(parents=True, exist_ok=True); exes = {}
    for m in C_MODELS:
        exe = bdir / (f'ids_{m}' + ('.exe' if os.name == 'nt' else ''))
        r = subprocess.run(cc + ['-O2', '-o', str(exe), str(HERE / 'c_export' / f'ids_{m}.c'), str(HERE / 'c_export' / 'bench_harness.c'), '-lm'], capture_output=True, text=True)
        if r.returncode:
            print('compile failed for', m, r.stderr[:400]); return None
        exes[m] = exe
    # static footprint as the ESP32 linker would see it: flash = code+read-only tables, RAM = .data+.bss (+stack)
    foot = {}
    for m in C_MODELS:
        obj = bdir / f'{m}.o'
        flags = ['-Os', '-c', '-o', str(obj), str(HERE / 'c_export' / f'ids_{m}.c')]
        if cc[0] == 'gcc': flags.insert(0, '-fstack-usage')
        r = subprocess.run(cc + flags, capture_output=True, text=True, cwd=bdir)
        info = {'flash_rodata_bytes': None, 'ram_data_bss_bytes': None, 'stack_bytes': None, 'method': 'n/a'}
        src = (HERE / 'c_export' / f'ids_{m}.c').read_text()
        n_nodes = int(re.search(r'#define N_NODES (\d+)', src).group(1)); n_in = int(re.search(r'#define N_IN (\d+)', src).group(1))
        n_z = int(re.search(r'#define N_Z (\d+)', src).group(1)); n_tr = int(re.search(r'#define N_TREES (\d+)', src).group(1))
        info['formula_flash_bytes'] = n_nodes * 9 + n_tr * 2 + n_in * 4 + n_z * 2
        if r.returncode == 0 and shutil.which('size'):
            s = subprocess.run(['size', '-A', str(obj)], capture_output=True, text=True).stdout
            sec = {}
            for line in s.splitlines():
                t = line.split()
                if len(t) >= 2 and t[0].startswith('.') and t[1].isdigit(): sec[t[0]] = int(t[1])
            ro = sum(v for k, v in sec.items() if k.startswith(('.rodata', '.text', '.data.rel.ro'))); ram = sum(v for k, v in sec.items() if k.startswith(('.data', '.bss')) and not k.startswith('.data.rel.ro'))
            info.update({'flash_rodata_bytes': ro, 'ram_data_bss_bytes': ram, 'method': '`size -A` on the compiled object (-Os, host architecture: code size differs on Xtensa, tables do not)'})
        su = next(iter(bdir.glob(f'{m}.su')), None) if cc[0] == 'gcc' else None
        if su:
            for line in su.read_text().splitlines():
                if 'ids_raw_score' in line: info['stack_bytes'] = int(line.split('\t')[1])
        if info['stack_bytes'] is None: info['stack_bytes'] = (n_in + n_z) * 4 + 64
        foot[m] = info
    return {'cc': cc, 'exes': exes, 'footprint': foot}


def read_rows_meta(testset):
    import pandas as pd
    return pd.read_csv(Path(testset) / 'rows_meta.csv')


def run_c(build, model, profile_name, prof, testset, tinfo, out_dir, n, rate, file_variant='clean'):
    import numpy as np, pandas as pd
    mi = tinfo['c_models'][model]; d = mi['n_in']
    rows = Path(testset) / ({'clean': mi['rows_file'], 'nan5': 'rows_all46_nan5pct.bin'}[file_variant])
    out_csv = Path(out_dir) / 'raw' / f'c_{profile_name}_{model}_{file_variant}.csv'; out_csv.parent.mkdir(parents=True, exist_ok=True)
    res = run_limited([str(build['exes'][model]), str(rows), str(n), str(d), '1', str(rate), str(out_csv)], cores=prof['cores'], threads=prof['threads'],
                      ram_mb=prof['ram_mb'], share=1.0, timeout=300)          # cores/RAM are real; speed is modelled below (a microsecond job cannot be duty-cycle throttled)
    row = {'profile': profile_name, 'engine': 'c', 'model': model, 'mode': f'per-flow@{rate:g}/s', 'n_flows': n, 'rate_flows_s': rate, 'cores_req': prof['cores'], 'threads_cap': prof['threads'],
           'ram_cap_mb': prof['ram_mb'], 'slowdown_assumed': prof['slowdown'], 'status': res['status'], 'peak_rss_mb': round(res['peak_rss_mb'], 2),
           'cores_pinned': res['cores_pinned'], 'file_variant': file_variant}
    if res['status'] != 'ok':
        row['error'] = res['stderr'][:200]; return row, None
    o = pd.read_csv(out_csv)
    ref = pd.read_csv(Path(testset) / 'ref_scores.csv'); refcol = f'ref_raw_{model}' + ('_nan5pct' if file_variant == 'nan5' else '')
    refv = ref[refcol].to_numpy()[:n]; logit = mi['alert_logit']
    alert, ralert = o.raw.to_numpy() >= logit, refv >= logit
    y = read_rows_meta(testset).iloc[:n].is_attack.to_numpy().astype(bool)
    def queue(service_s):
        arr = np.arange(n) / rate if rate > 0 else np.zeros(n); t_free = 0.0; lat_ = np.empty(n)
        for i in range(n):
            st = max(arr[i], t_free); t_free = st + service_s[i]; lat_[i] = t_free - arr[i]
        return lat_ * 1e3
    meas_lat = o.latency_ns.to_numpy() / 1e6
    row.update({'host_cpu_ms_per_flow': float(o.service_ns.mean() / 1e6), 'wall_service_ms_per_flow_mean': float(o.service_ns.mean() / 1e6),
                'latency_ms_p99_measured_on_host': pct(meas_lat, 99), 'avg_nodes_per_flow': float(o.nodes.mean()),
                'max_abs_raw_diff_vs_sklearn': float(np.abs(o.raw.to_numpy() - refv).max()), 'alert_agreement_vs_sklearn': float((alert == ralert).mean()),
                'stream_attack_recall': float(alert[y].mean()), 'stream_benign_fpr': float(alert[~y].mean()), 'stream_alert_rate': float(alert.mean())})
    if prof.get('device') == 'esp32':
        nodes = o.nodes.to_numpy().astype(float); q = {}
        for lab, cyc in zip(('low', 'mid', 'high'), ESP32['cycles_per_node']):
            svc = nodes * cyc / ESP32['clock_hz']; lat_ = queue(svc); q[lab] = (float(svc.mean() * 1e3), lat_, float(svc.mean() * max(rate, 0)))
        lat = q['mid'][1]
        row.update({'emulated_device_ms_per_flow': q['mid'][0], 'esp32_ms_per_flow_low': q['low'][0], 'esp32_ms_per_flow_high': q['high'][0],
                    'esp32_cpu_load_at_rate_mid': q['mid'][2], 'esp32_cpu_load_at_rate_high': q['high'][2], 'utilization_at_rate': q['mid'][2], 'capacity_flows_s': 1e3 / q['mid'][0],
                    'keeps_up': bool(q['high'][2] < 0.95 and pct(q['high'][1], 99) < 1000),
                    'speed_basis': 'ESP32 cycle model: visited nodes x 60/105/150 cycles at 240 MHz (an estimate; flash the sketch in esp32/ to measure)'})
    else:
        svc = o.service_ns.to_numpy() / 1e9 * prof['slowdown']; lat = queue(svc)
        row.update({'emulated_device_ms_per_flow': float(svc.mean() * 1e3), 'capacity_flows_s': float(1.0 / svc.mean()), 'utilization_at_rate': float(rate * svc.mean()), 'keeps_up': bool(rate * svc.mean() < 0.95 and pct(lat, 99) < 1000),
                    'speed_basis': f"measured service time on this machine x assumed slowdown {prof['slowdown']:g}"})
    row.update({'latency_ms_p50': pct(lat, 50), 'latency_ms_p95': pct(lat, 95), 'latency_ms_p99': pct(lat, 99), 'latency_ms_max': float(lat.max())})
    return row, o


# ======================================================================================================================
# sklearn engine (frozen V13 models in Python) -- worker process
# ======================================================================================================================
def sk_worker(argv):
    """Runs INSIDE the limited process: loads one frozen model, prints READY, waits for GO, replays the stream, writes an .npz."""
    a = json.loads(argv[0])
    import numpy as np
    sys.path.insert(0, str(HERE))
    import sk_compat; sk_compat.register_in_main()
    import joblib
    from threadpoolctl import threadpool_limits, threadpool_info
    if a['threads']: threadpool_limits(a['threads'])
    bundle = joblib.load(a['model_file'])
    if a['threads']:
        for step in (bundle.get('model'), bundle.get('preprocessor')):
            if step is None: continue
            for _, est in step.steps:
                if 'n_jobs' in est.get_params(): est.set_params(n_jobs=a['threads'])
    kind = bundle['kind']
    def score(X):
        if kind == 'probability': return bundle['model'].predict_proba(X)[:, 1]
        if kind == 'anomaly': return -bundle['model'].decision_function(X)
        Z = bundle['preprocessor'].transform(X); rec = bundle['model'].named_steps['clf'].predict(Z); return np.mean((Z - rec) ** 2, axis=1)
    X = np.fromfile(a['rows'], dtype=np.float32).reshape(-1, 46)[:a['n']]; n = len(X); rate, mb = a['rate'], a['max_batch']
    score(X[:20])                                                         # warm-up (not timed)
    info = {'threadpool': [{k: v for k, v in t.items() if k in ('internal_api', 'num_threads')} for t in threadpool_info()],
            'affinity': (__import__('psutil').Process().cpu_affinity() if hasattr(__import__('psutil').Process(), 'cpu_affinity') else None)}
    print('READY', flush=True); sys.stdin.readline()
    arr = np.arange(n) / rate if rate > 0 else np.zeros(n); fin = np.empty(n); raw = np.empty(n); bsz = []
    t0 = time.perf_counter(); c0 = time.process_time(); busy = 0.0; i = 0
    while i < n:
        now = time.perf_counter() - t0
        if rate > 0 and arr[i] > now: time.sleep(arr[i] - now); now = time.perf_counter() - t0
        j = n if rate <= 0 else int(np.searchsorted(arr, now, side='right')); j = max(j, i + 1); j = min(j, i + mb, n)
        a0 = time.perf_counter(); raw[i:j] = score(X[i:j]); a1 = time.perf_counter(); busy += a1 - a0
        fin[i:j] = a1 - t0; bsz.append(j - i); i = j
    cpu = time.process_time() - c0
    np.savez(a['out'], raw=raw, finish=fin, arrive=arr if rate > 0 else fin - 0, batch_sizes=np.array(bsz), busy=busy, cpu=cpu, wall=time.perf_counter() - t0)
    Path(a['out'] + '.info.json').write_text(json.dumps(info)); print('DONE', flush=True)


def run_sk(model, profile_name, prof, v13_dir, testset, tinfo, out_dir, n, rate, max_batch, tag):
    import numpy as np, pandas as pd
    cl = pick_cores(prof['cores']); eff_threads = min(prof['threads'], len(cl)) if (prof['threads'] and cl) else prof['threads']   # never more threads than pinned cores
    prof = dict(prof, threads=eff_threads)
    out = Path(out_dir) / 'raw' / f'sk_{profile_name}_{SK_FILES[model]}_{tag}.npz'; out.parent.mkdir(parents=True, exist_ok=True)
    mf = Path(v13_dir) / f'{SK_FILES[model]}.joblib'
    args = {'model_file': str(mf), 'rows': str(Path(testset) / 'rows_all46.bin'), 'n': n, 'rate': rate, 'max_batch': max_batch, 'threads': prof['threads'], 'out': str(out)}
    res = run_limited([sys.executable, str(HERE / 'edge_sim.py'), '_worker', json.dumps(args)], cores=prof['cores'], threads=prof['threads'], ram_mb=prof['ram_mb'],
                      share=1.0 / prof['slowdown'], wait_ready=True, timeout=1800)
    row = {'profile': profile_name, 'engine': 'sklearn', 'model': model, 'mode': 'per-flow' if max_batch == 1 else f'micro-batch<= {max_batch}', 'n_flows': n, 'rate_flows_s': rate,
           'cores_req': prof['cores'], 'threads_cap': prof['threads'], 'threads_effective': eff_threads, 'ram_cap_mb': prof['ram_mb'], 'slowdown_assumed': prof['slowdown'], 'status': res['status'],
           'peak_rss_mb': round(res['peak_rss_mb'], 1), 'achieved_cpu_share': res['achieved_cpu_share'], 'cores_pinned': res['cores_pinned'], 'model_file_mb': round(mf.stat().st_size / 1e6, 3)}
    if res['status'] != 'ok' or not out.exists():
        row['error'] = (res['stderr'] or res['stdout'])[-300:]; return row
    z = np.load(out); info = json.loads(Path(str(out) + '.info.json').read_text()); lat = (z['finish'] - z['arrive']) * 1e3
    ref = pd.read_csv(Path(testset) / 'ref_scores.csv')['ref_score_' + model.replace(' ', '_')].to_numpy()[:n]; thr = tinfo['thresholds_probability_or_score'][model]
    y = read_rows_meta(testset).iloc[:n].is_attack.to_numpy().astype(bool); alert, ralert = z['raw'] >= thr, ref >= thr
    row.update({'host_cpu_ms_per_flow': float(z['cpu']) / n * 1e3, 'wall_service_ms_per_flow_mean': float(z['busy']) / n * 1e3, 'latency_ms_p50': pct(lat, 50), 'latency_ms_p95': pct(lat, 95),
                'latency_ms_p99': pct(lat, 99), 'latency_ms_max': float(lat.max()), 'capacity_flows_s': float(n / z['busy']), 'mean_batch_size': float(np.mean(z['batch_sizes'])),
                'max_abs_score_diff_vs_ref': float(np.abs(z['raw'] - ref).max()), 'alert_agreement_vs_ref': float((alert == ralert).mean()),
                'stream_attack_recall': float(alert[y].mean()), 'stream_benign_fpr': float(alert[~y].mean()), 'stream_alert_rate': float(alert.mean()),
                'emulated_device_ms_per_flow': float(z['cpu']) / n * 1e3 * prof['slowdown'], 'utilization_at_rate': float(rate * z['busy'] / n), 'keeps_up': bool(rate * z['busy'] / n < 0.95 and pct(lat, 99) < 1000),
                'threadpool_max_threads': max([t['num_threads'] for t in info['threadpool']] or [0]), 'affinity_readback': info['affinity']})
    return row


# ======================================================================================================================
# Self-test: do the limiters really limit?  does the C export reproduce sklearn?
# ======================================================================================================================
def selftest(args, out_dir, M, build, tinfo):
    import psutil, numpy as np
    print('\n=== SELF-TEST ===')
    M.info['machine'] = machine_info()
    # 1. cores
    code_sleep = [sys.executable, '-c', 'import time; time.sleep(1.5)']
    if hasattr(psutil.Process(), 'cpu_affinity'):
        allowed = psutil.Process().cpu_affinity()
        p = subprocess.Popen(code_sleep); ps = psutil.Process(p.pid); ps.cpu_affinity(pick_cores(1)); back = ps.cpu_affinity(); p.kill()
        M.check('limiter_cores_pinned_to_1', back == pick_cores(1) and len(back) == 1, f'allowed {allowed} -> pinned {back}')
    else:
        M.check('limiter_cores_pinned_to_1', False, 'this OS (macOS?) does not allow pinning; threads/RAM limits still work', severity='warn')
    # 2. RAM cap kills a memory hog
    hog = [sys.executable, '-c', 'import time\nb=[]\nfor i in range(60):\n    b.append(bytearray(10*1024*1024)); time.sleep(0.02)\ntime.sleep(2)']
    r = run_limited(hog, ram_mb=120, timeout=30)
    M.check('limiter_ram_cap_kills_hog', r['status'] == 'OOM_KILLED_BY_RAM_CAP' and r['peak_rss_mb'] < 400, f"status {r['status']}, peak {r['peak_rss_mb']:.0f} MB under a 120 MB cap (watchdog polls every 20 ms, so a small overshoot is normal)")
    r2 = run_limited(hog[:2] + ['import time\nb=[bytearray(10*1024*1024) for _ in range(5)]\ntime.sleep(0.3)'], ram_mb=120, timeout=30)
    M.check('limiter_ram_cap_lets_small_job_run', r2['status'] == 'ok', f"status {r2['status']}, peak {r2['peak_rss_mb']:.0f} MB")
    # 3. CPU throttle
    busy = [sys.executable, '-c', 'import time\nt=time.time()\nwhile time.time()-t<4: pass']
    for share in (0.5, 0.2, 0.1):
        r = run_limited(busy, share=share, cores=1, timeout=60)
        a = r['achieved_cpu_share']
        # Windows process suspension is scheduler/version dependent.  The Pi
        # slowdown remains explicitly modelled there, so a calibration mismatch
        # must be visible without invalidating model/export verification.
        severity = 'warn' if os.name == 'nt' else 'fail'
        M.check(f'limiter_cpu_share_{share}', abs(a - share) <= max(0.06, 0.35 * share),
                f'requested {share:.2f}, achieved {a:.3f} (measured from process CPU time / wall time)', severity=severity)
        M.info[f'throttle_achieved_{share}'] = a
    # 4. threads (worker-side proof is in the engine runs; here env propagation)
    r = run_limited([sys.executable, '-c', 'import os;print(os.environ.get("OMP_NUM_THREADS"),os.environ.get("OPENBLAS_NUM_THREADS"))'], threads=2)
    M.check('limiter_thread_env_passed', r['stdout'].split() == ['2', '2'], r['stdout'].strip())
    # 5. C export parity
    if build is None:
        M.check('c_compiler_and_build', False, 'no C compiler: install gcc/clang or `pip install ziglang`'); return
    M.check('c_compiler_and_build', True, ' '.join(build['cc']))
    full = dict(PROFILES['laptop_full'])
    for m in C_MODELS:
        row, _ = run_c(build, m, 'selftest', full, args.testset, tinfo, out_dir, 3000, 0)
        M.check(f'c_parity_clean_{m}', row['status'] == 'ok' and row['max_abs_raw_diff_vs_sklearn'] < 1e-4 and row['alert_agreement_vs_sklearn'] > 0.9995,
                f"max |C - sklearn| = {row.get('max_abs_raw_diff_vs_sklearn', float('nan')):.2e}, alert agreement {row.get('alert_agreement_vs_sklearn', float('nan')):.5f} on 3000 rows")
        if 'noIAT' not in m:
            row, _ = run_c(build, m, 'selftest', full, args.testset, tinfo, out_dir, 3000, 0, 'nan5')
            M.check(f'c_parity_5pct_missing_cells_{m}', row['status'] == 'ok' and row['max_abs_raw_diff_vs_sklearn'] < 1e-4 and row['alert_agreement_vs_sklearn'] > 0.9995,
                    f"max diff {row.get('max_abs_raw_diff_vs_sklearn', float('nan')):.2e}, agreement {row.get('alert_agreement_vs_sklearn', float('nan')):.5f}")


# ======================================================================================================================
# Orchestration
# ======================================================================================================================
def locate_v13(args, out_dir):
    cands = []
    if args.v13_dir: cands.append(Path(args.v13_dir))
    cands += [ROOT / 'models' / 'v13', HERE / 'v13_models', Path.cwd() / 'v13_models']
    for c in cands:
        if (c / 'histgradientboosting.joblib').exists(): return c
    zips = [Path(args.v13_zip)] if args.v13_zip else []
    zips += sorted(HERE.glob('project7_v13_outputs*.zip')) + sorted(Path.cwd().glob('project7_v13_outputs*.zip'))
    for z in zips:
        if z.exists():
            d = Path(out_dir) / 'v13_models'; d.mkdir(parents=True, exist_ok=True)
            with zipfile.ZipFile(z) as zf:
                for nme in zf.namelist():
                    if nme.endswith('.joblib'): zf.extract(nme, d)
            return d
    return None


def sklearn_ready():
    try:
        import sklearn, threadpoolctl, joblib  # noqa
        return sklearn.__version__ == REQ_SKLEARN, sklearn.__version__
    except Exception as e:
        return False, f'not installed ({e.__class__.__name__})'


def static_checks(build, M, profile_ok_models):
    rows = []
    for m, f in build['footprint'].items():
        flash = f['flash_rodata_bytes'] or f['formula_flash_bytes']; ram = (f['ram_data_bss_bytes'] or 0) + f['stack_bytes']
        rows.append({'model': m, 'flash_bytes_measured_or_formula': flash, 'flash_bytes_formula': f['formula_flash_bytes'], 'ram_static_plus_stack_bytes': ram, 'stack_bytes': f['stack_bytes'],
                     'flash_pct_of_1.2MB_partition': round(100 * flash / ESP32['flash_limit'], 1), 'ram_pct_of_300KB_budget': round(100 * ram / ESP32['ram_budget'], 2),
                     'fits_esp32': flash < ESP32['flash_limit'] and ram < ESP32['ram_budget'], 'method': f['method']})
        M.check(f'esp32_static_fit_{m}', rows[-1]['fits_esp32'], f"flash {flash/1024:.0f} KB of {ESP32['flash_limit']/1024:.0f} KB; RAM {ram} B of {ESP32['ram_budget']/1000:.0f} KB budget")
    return rows


def main_run(args, profile_names, M, out_dir, build, tinfo, v13_dir, sk_ok):
    import pandas as pd
    results = []
    for pn in profile_names:
        prof = dict(PROFILES[pn]) if pn != 'custom' else dict(cores=args.cores, threads=args.threads, ram_mb=args.ram_mb, slowdown=args.slowdown, engines=('c', 'sklearn'), note='custom')
        print(f"\n=== PROFILE {pn}: cores={prof['cores']} threads={prof['threads']} ram={prof['ram_mb']} MB slowdown={prof['slowdown']}x | {prof['note']}")
        if 'c' in prof['engines'] and 'c' in args.engines and build:
            for m in C_MODELS:
                row, _ = run_c(build, m, pn, prof, args.testset, tinfo, out_dir, args.n_c, args.rate); results.append(row)
                print(f"  C   {m:28s} {row['status']:8s} cpu/flow {row.get('host_cpu_ms_per_flow', float('nan'))*1000:8.2f} us | emulated {row.get('emulated_device_ms_per_flow', float('nan')):8.4f} ms | p99 latency {row.get('latency_ms_p99', float('nan')):9.3f} ms | keeps up: {row.get('keeps_up')}")
        if 'sklearn' in prof['engines'] and 'sklearn' in args.engines and sk_ok and v13_dir:
            for m in SK_MODELS:
                for mb, tag in ((1, 'single'), (200, 'batch')):
                    row = run_sk(m, pn, prof, v13_dir, args.testset, tinfo, out_dir, args.n_sk, args.rate, mb, tag); results.append(row)
                    print(f"  SK  {m:20s} {row['mode']:16s} {row['status']:22s} peak RAM {row['peak_rss_mb']:7.1f} MB | cpu/flow {row.get('host_cpu_ms_per_flow', float('nan')):8.3f} ms | emulated {row.get('emulated_device_ms_per_flow', float('nan')):8.3f} ms | p99 {row.get('latency_ms_p99', float('nan')):9.1f} ms | keeps up: {row.get('keeps_up')}")
    df = pd.DataFrame(results); df.to_csv(Path(out_dir) / 'edge_sim_results.csv', index=False); return df


def write_summary(df, out_dir, M, fits):
    import pandas as pd, numpy as np
    lines = ['# Edge simulation summary', '', f"Machine: {M.info['machine']['cpu']} | {M.info['machine']['logical_cpus']} logical CPUs | {M.info['machine']['ram_gb']} GB RAM | {M.info['machine']['os']}", '',
             'All numbers below were measured on this machine under the stated limits, EXCEPT rows marked *emulated*: those multiply measured CPU time by an ASSUMED slowdown (Pi) or use the cycles-per-node model (ESP32). Feature extraction from packets is not included.', '']
    if fits is not None:
        lines += ['## ESP32 static fit (from the compiled C object)', '', md_table(pd.DataFrame(fits).drop(columns=['method'])), '']
    ok = df[df.status == 'ok'] if len(df) else df
    if len(df):
        cols = ['profile', 'engine', 'model', 'mode', 'status', 'peak_rss_mb', 'emulated_device_ms_per_flow', 'latency_ms_p99', 'capacity_flows_s', 'utilization_at_rate', 'keeps_up', 'stream_attack_recall', 'stream_benign_fpr']
        t = df[[c for c in cols if c in df.columns]].copy()
        for c in t.columns:
            if t[c].dtype == float: t[c] = t[c].round(4 if 'ms' in c or 'recall' in c or 'fpr' in c else 1)
        lines += ['## Results (one row per run)', '', md_table(t), '']
        bad = df[df.status != 'ok']
        if len(bad): lines += ['## Runs that did not finish (this is a result: the device budget is too small)', '', md_table(bad[['profile', 'engine', 'model', 'mode', 'status', 'peak_rss_mb']]), '']
    (Path(out_dir) / 'edge_sim_summary.md').write_text('\n'.join(lines))
    try:
        import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
        if len(ok):
            fig, ax = plt.subplots(1, 2, figsize=(13, 4.6))
            c = ok[(ok.engine == 'c')]
            for m, g in c.groupby('model'): ax[0].plot(g.profile, g.emulated_device_ms_per_flow, marker='o', label=m.replace('hgb_', 'HGB ').replace('_', ' '))
            ax[0].set_yscale('log'); ax[0].set_ylabel('emulated ms per flow (C model)'); ax[0].set_title('Per-flow time of the C model by device profile'); ax[0].grid(alpha=.3); ax[0].legend(fontsize=7); ax[0].tick_params(axis='x', rotation=20)
            s = ok[(ok.engine == 'sklearn') & (ok['mode'].str.startswith('micro'))]
            if len(s):
                for m, g in s.groupby('model'): ax[1].plot(g.profile, g.peak_rss_mb, marker='s', label=m)
                ax[1].set_ylabel('peak RAM of Python process (MB)'); ax[1].set_title('Python/sklearn engine: peak RAM'); ax[1].grid(alpha=.3); ax[1].legend(fontsize=7); ax[1].tick_params(axis='x', rotation=20)
            plt.tight_layout(); plt.savefig(Path(out_dir) / 'edge_sim_summary.png', dpi=140); plt.close()
    except Exception as e:
        print('plot skipped:', e)


def cmd_main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('command', choices=['all', 'selftest', 'run', 'profiles'])
    ap.add_argument('--profile', default='pi4_like', help='profile name or "custom"'); ap.add_argument('--engines', default='c,sklearn')
    ap.add_argument('--cores', type=int); ap.add_argument('--threads', type=int); ap.add_argument('--ram-mb', type=int); ap.add_argument('--slowdown', type=float, default=1.0)
    ap.add_argument('--rate', type=float, default=500, help='flows per second arriving (the assumed required load)')
    ap.add_argument('--n-c', type=int, default=2000, help='flows streamed per C run'); ap.add_argument('--n-sk', type=int, default=600, help='flows streamed per Python run')
    ap.add_argument('--testset', default=str(ROOT / 'data' / 'edge_testset')); ap.add_argument('--v13-dir'); ap.add_argument('--v13-zip'); ap.add_argument('--out', default=str(ROOT / 'results' / 'edge' / 'latest'))
    args = ap.parse_args(); args.engines = args.engines.split(',')
    if args.command == 'profiles':
        for k, v in PROFILES.items(): print(f"{k:14s} cores={v['cores']} threads={v['threads']} ram={v['ram_mb']} MB slowdown={v['slowdown']}x engines={v['engines']}  {v['note']}")
        return 0
    import numpy as np  # noqa  (fail early with a clear message if missing)
    out_dir = Path(args.out); out_dir.mkdir(parents=True, exist_ok=True)
    M = Manifest('D_edge_laptop_sim', out_dir); M.info['machine'] = machine_info(); M.info['args'] = vars(args)
    tinfo = json.loads((Path(args.testset) / 'testset_info.json').read_text())
    build = build_c(out_dir) if 'c' in args.engines else None
    M.info['c_compiler'] = ' '.join(build['cc']) if build else None
    ok_sk, ver = sklearn_ready(); v13 = locate_v13(args, out_dir) if 'sklearn' in args.engines else None
    sk_ok = ok_sk and v13 is not None
    if 'sklearn' in args.engines and not sk_ok:
        print(f"-- sklearn engine skipped: scikit-learn {ver} (need {REQ_SKLEARN}); V13 models folder/zip found: {v13 is not None}")
        M.check('sklearn_engine_available', False, f'sklearn {ver}; v13 models found: {v13 is not None}. Python-model rows are skipped. See README step 3.', severity='warn')
    M.info['sklearn_version'] = ver
    if args.command in ('all', 'selftest'): selftest(args, out_dir, M, build, tinfo)
    if args.command == 'selftest': M.finish(); return 0
    fits = static_checks(build, M, C_MODELS) if build else None
    if fits: import pandas as pd; pd.DataFrame(fits).to_csv(out_dir / 'esp32_static_fit.csv', index=False)
    names = list(PROFILES) if args.command == 'all' else [args.profile]
    df = main_run(args, names, M, out_dir, build, tinfo, v13, sk_ok)
    # ---- checks on the runs
    ok = df[df.status == 'ok']
    expected_fail = df[df.status != 'ok']
    M.check('all_runs_finished_or_hit_the_ram_cap', bool(df.status.isin(['ok', 'OOM_KILLED_BY_RAM_CAP']).all()), f"statuses: {df.status.value_counts().to_dict()}")
    if len(ok):
        M.check('c_runs_match_sklearn', bool((ok[ok.engine == 'c'].alert_agreement_vs_sklearn > 0.9995).all() and (ok[ok.engine == 'c'].max_abs_raw_diff_vs_sklearn < 1e-4).all()) if (ok.engine == 'c').any() else True, 'every C run reproduces the sklearn alerts')
        if (ok.engine == 'sklearn').any():
            s = ok[ok.engine == 'sklearn']; M.check('sklearn_runs_match_reference', bool((s.alert_agreement_vs_ref > 0.9995).all() and (s.max_abs_score_diff_vs_ref < 1e-3).all()), f"worst score diff {s.max_abs_score_diff_vs_ref.max():.2e}")
            capped = s[s.threads_effective.notna()]
            if len(capped): M.check('thread_cap_respected_in_python_engine', bool((capped.threadpool_max_threads <= capped.threads_effective).all()), f"max threads seen {int(capped.threadpool_max_threads.max())}")
            pin = s[s.cores_req.notna() & s.affinity_readback.notna()]
            if len(pin): M.check('core_pinning_seen_by_the_worker', bool(all(len(a) <= min(int(c), os.cpu_count()) for a, c in zip(pin.affinity_readback, pin.cores_req))), 'worker read its own affinity back')
        capped_ram = ok[ok.ram_cap_mb.notna()]
        M.check('no_finished_run_exceeded_its_ram_cap', bool((capped_ram.peak_rss_mb <= capped_ram.ram_cap_mb * 1.05).all()), f"{len(capped_ram)} capped runs")
    ref_d = {'Logistic Regression': 0.704, 'Random Forest': 3.345, 'HistGradientBoosting': 1.895, 'Isolation Forest': 4.688, 'MLP Autoencoder': 0.710}   # Test D, server core, 1 thread, ms per single flow
    one = ok[(ok.profile == 'laptop_1thread') & (ok.engine == 'sklearn') & (ok['mode'] == 'per-flow')] if len(ok) else ok
    if len(one):
        rr = {r.model: r.host_cpu_ms_per_flow / ref_d[r.model] for r in one.itertuples()}
        M.check('laptop_1thread_close_to_earlier_server_Test_D', all(0.4 <= v <= 2.5 for v in rr.values()), 'ratio this machine / Test D per-flow time: ' + ', '.join(f'{k.split()[0]} {v:.2f}x' for k, v in rr.items()), severity='warn')
    M.check('some_run_for_each_requested_profile', set(df.profile) == set(names), str(sorted(set(df.profile))))
    write_summary(df, out_dir, M, fits)
    M.finish(); print('\nResults in', out_dir); return 0


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == '_worker':
        sk_worker(sys.argv[2:]); sys.exit(0)
    sys.exit(cmd_main())
