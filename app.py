"""Jo-box app v5.4.4: triple watcher + radar — FLOP, RackNerd, Delphi,
flop_agent, bounty_radar, testnet_radar (24/7).

- bounty_radar: every 60 min — NEW free bug-bounty/audit programs
  (Sherlock API JSON, Cantina embedded JSON, Code4rena tiles).
  Immunefi NOT readable (JS-only list) — skipped, see radar section.
- testnet_radar: every 60 min — NEW incentivized testnets
  (airdrops.io/latest filtered by "testnet", 99airdrops testnet list,
  airdropalert.com/testnet-airdrops as backup leg — airdrops.io 403s
  from cloud egress IPs, verified 24 Nov 2026).
  Alert only for items never seen before (seen-set in state.json).
  Radar source errors alert Discord ONCE on OK->ERR and ERR->OK
  transitions (state["radar_errors"]); no spam while an error persists.
- trac_probe (v5.4.3): one-shot boot probe — node/npm/disk/mem/egress untuk
  Trac Testnet Challenge (butuh Node >= 22.13); hasil ke state + Discord.
  Read-only; tidak mengubah watcher, wallet, atau kredensial apa pun.
- trac_udp_probe (v5.4.4): one-shot boot probe — cek UDP keluar (DNS ke
  8.8.8.8:53 sebagai kontrol + DHT ping ke 3 bootstrap node HyperDHT);
  penentu apakah node Trac bisa sync dari box ini. Hasil ke state + Discord.
  Read-only; tidak mengubah watcher, wallet, atau kredensial apa pun.
- trac_node_install (v5.5.0): one-shot — pasang Node v22.23.5 (binary resmi
  nodejs.org, SHA256 terverifikasi lawan SHASUMS256.txt) ke folder app;
  idempotent, jalan di thread sendiri. Hasil ke state + Discord.
- trac_node_trial (v5.5.0): one-shot — uji node Trac sungguhan: clone repo
  Challenge (pin commit 8fa8137 = v0.2.16, sama dengan validator Jo),
  npm ci --ignore-scripts, start --network testnet --read-only (mode BACA
  SAJA: tanpa wallet/keypair, tanpa faucet, tanpa join, tanpa misi, tanpa
  belanja — node hanya sync sebagai peer), lalu poll status --json 10 menit.
  Penentu apakah Nodaroo bisa jadi host validator ketiga. Hasil ke log +
  state["trac_node_trial"] + Discord. Node dibiarkan jalan sebagai peer
  bila sync.
- trac_validator3_setup (v5.6.0): validator ketiga di Nodaroo — stop sesi
  reader -> wallet create (alamat baru) -> start wallet-backed ->
  check-whitelist -> request-whitelist TANPA --confirm-tnk
  (joinWhenWhitelisted:false, pola validator Jo 2 Des 2026 — TIDAK
  auto-join) -> pantau tiap 10 menit: begitu whitelisted DAN saldo
  >= 0.33 TNK -> validator join --confirm-tnk 0.33 (CLI menolak bila
  bukan persis 0.33 = 0.30 stake + 0.03 fee). Faucet 5 TNK diklaim Jo
  lewat browser begitu alamat diketahui — BUKAN dari thread ini.
  Disetujui user 4 Des 19:49 WIB ("Ya, jadikan validator ketiga") —
  pengecualian eksplisit atas prinsip satu wallet: satu wallet per
  host validator. Hasil ke log + state["trac_validator3"] + Discord.
- v5.6.1 (perbaikan balapan 4 Des 19:58 WIB): wallet create gagal
  ERR_MODULE_NOT_FOUND (@modelcontextprotocol/sdk) karena validator3 jalan
  BERSAMAAN dengan npm ci trial yang masih memasang dependensi — dan trial
  jalan ulang tiap boot karena kunci trac_* tidak ikut dimuat ulang dari
  state.json. Perbaikan: (1) kunci trac_* masuk daftar restore state;
  (2) trial menandai TRAC_DEPS_READY begitu npm ci sukses (atau langsung
  bila dilewati karena sudah sync); (3) validator3 menunggu event itu
  sebelum wallet create.
- v5.6.2 (perbaikan start gagal 4 Des 20:02 WIB): wallet ketiga BERHASIL
  dibuat (testtrac17fldcs3t0e6fnr8eccavmnh9k64gl2nuermudgz39prz6rgg68us7zxjz2)
  tapi start wallet-backed mati dalam 2 detik ("The Challenge did not
  start"). Dugaan: lock basi dari reader boot sebelumnya yang dibunuh
  restart container — claim() CLI menolak bila pid pemilik lock masih
  hidup (pid bisa terpakai ulang). Perbaikan: sebelum start, bersihkan
  control.lock/info/token HANYA bila pid pemiliknya mati (meniru claim());
  bila start tetap gagal, cetak ekor lab.log + msb.log ke console supaya
  penyebab aslinya kelihatan di screenshot berikutnya.
- v5.6.3 (perbaikan setup berhenti 4 Des 20:30 WIB): thread berhenti
  "sudah 3x gagal" — percobaan ke-3 (di restart yang tidak terfoto)
  gagal di wallet create karena wallet 20:02 SUDAH ADA; CLI menolak
  menimpa (EEXIST "already exists", link() gagal bila keypair.json ada),
  jadi wallet 20:02 AMAN dan klaim faucet tetap ke alamat yang benar.
  Perbaikan: sebelum create, jalankan wallet show (bekerja offline) —
  bila alamat ada, pakai dan lewati create; batas percobaan 3 -> 5;
  state setup-start kini mempertahankan alamat (merge, bukan timpa).
- v5.6.4 (perbaikan join tidak pernah jalan 4 Des 22:03 WIB): pantauan
  21:53 + 22:03 menunjukkan whitelist=whitelisted balance=5 tapi join
  TIDAK PERNAH dieksekusi (tidak ada baris JOIN, saldo tetap 5).
  Penyebab: status --json CLI mengembalikan balance sebagai STRING
  (tnk = bigIntToDecimalString di src/rails.mjs) — sedangkan gerbang
  join memakai isinstance(balance, (int, float)) sehingga bal jadi 0
  dan syarat bal >= 0.33 selalu gagal, diam-diam. Perbaikan: ubah
  balance ke float (gagal -> 0); log pantauan kini menampilkan bal
  hasil konversi; siklus pantau pertama langsung jalan saat boot
  (sleep 600 dipindah ke akhir loop) supaya join tidak menunggu 10
  menit lagi setelah restart.
- v5.6.5 (perbaikan sesi tidak kembali setelah restart 4 Des 22:12 WIB):
  boot v5.6.4 menunjukkan watch pertama whitelist=None balance=None
  bal=0 validator=None — sesi mati karena restart container membunuh
  session daemon, sementara thread melewati blok setup (status sudah
  setup-done) sehingga tidak ada yang menjalankan start lagi; "TRAC-
  NODE-TRIAL: sudah synced (peers=59)" adalah state basi 19:32 WIB
  dari state.json, bukan sesi hidup. Perbaikan: di awal tiap siklus
  pantau, bila status menunjukkan sesi tidak jalan, bersihkan lock
  basi lalu start ulang wallet-backed (timeout 180); bila start gagal,
  cetak ekor log dan coba lagi siklus berikut (thread tidak mati).
- v5.6.6 (filter alert Discord 5 Des 18:52 WIB): perintah Tigor — hanya
  notif pantau box Nodaroo yang ke Discord, yang lain tidak perlu.
  alert() kini meneruskan ke Discord HANYA source trac-* (trac-probe,
  trac-udp-probe, trac-node-install, trac-node-trial, trac-validator-3);
  delphi/flop/flop_agent/racknerd/bounty_radar/testnet_radar tetap jalan
  + tercatat di log dan state["alerts"], tapi tidak ke Discord.
- v5.6.7 (notif bahasa manusia 5 Des 19:35 WIB): perintah Tigor — notif
  Discord harus bisa dipahami tanpa baca JSON. alert() trac-probe dan
  trac-udp-probe kini dirangkum ke kalimat biasa (_human_probe /
  _human_udp_probe); JSON mentah tetap di log + state. Node-install
  tidak lagi menampilkan path panjang, cukup versi. Pesan boot
  disederhanakan ke bahasa Indonesia.
- v5.6.8 (perbaikan validator tidak kembali setelah reboot 7 Des 2026):
  validator 3 mati ~43 jam (fee-share beku, saldo stuck 18,765 TNK)
  setelah reboot box 5 Des 18:34 WIB membunuh session daemon — padahal
  heartbeat watchdog jalan terus dan ps di box kosong (tidak ada proses
  trac/challenge). Penyebab: thread trac_validator3_setup() langsung
  return bila state == "joined" ("sudah validator — lewati") tanpa
  memeriksa sesi masih jalan; self-heal v5.6.5 hanya ada di loop pantau
  yang berakhir (return) begitu vstate == "validator". Perbaikan:
  penantian Node/deps + node_bin + cek repo dipindah ke sebelum
  early-return; "joined" kini diverifikasi sekali lewat status --json —
  bila running DAN validator.state == "validator", return seperti dulu;
  bila tidak (atau status tidak terbaca — fail-safe), state diubah ke
  "setup-done" lalu jatuh ke loop pantau yang sudah ada, self-heal di
  sana membersihkan lock basi + start ulang wallet-backed.

- FLOP: GET https://flop.finance/testnet/ every 2 min (1 min in the
  launch window 24 Nov 12:00-18:00 WIB); alert once when a marker
  (faucet/explorer/setup/claim/live) first appears or "draft" goes away.
- RackNerd: poll both LowEndTalk threads every 2 min; alert only on a
  NEW post by dustinc announcing a round: his own words (quotes stripped)
  with "first/next N" + (eligible|screenshot|photo|"shall receive");
  bandwidth confirmations never match (fixed 25 Nov 2026 — a quoted
  member "giveaway" caused false alerts on p404/p414).
  Comment text is extracted first — never raw body hash (dynamic content
  false-positives). Cloudflare 403/429 means "unknown", never "no round";
  back off 10 min. VM cron stays authoritative for RackNerd.
- Delphi: GET https://competition.delphi.fyi/markets.json every 5 min;
  alert once when it answers 200 with real JSON (currently 404).
- flop_agent: state machine DORMANT -> READY -> WAITING_FAUCET ->
  ACTIVE -> PAUSED. While the testnet is closed it only reads the
  open-markers watch_flop already tracks (state["flop"]) and logs.
  Faucet/inference/signing integration points are TODO placeholders
  (FAUCET_URL, INFERENCE_URL, sign_request) — no keys are ever read.
Alert sinks: Discord webhook (DISCORD_WEBHOOK env, or config.json in the
private repo tiVan0/jo-box-secrets, cloned at boot with USERNAME +
ACCESS_TOKEN — the token is never logged or kept on disk). Sejak v5.6.6
Discord hanya menerima alert trac-* (pantau box Nodaroo) — perintah
Tigor 5 Des 18:52 WIB; watcher lain tetap tercatat di log/state.
HTTP /status on the allocation port (Jo polls it), console + state.json.
Self-update: hourly `git pull`; if app.py changed and compiles, reload.
The panel console is NOT a shell (input goes to stdin).
"""
import hashlib
import html.parser
import json
import os
import platform
import re
import shutil
import socket
import struct
import subprocess
import sys
import tarfile
import threading
import time
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

REPO = "https://github.com/tiVan0/nodaroo-jo-box"
ALLOC_PORT = 25753  # se2.nodaroo.fun:25753
VERSION = "v5.6.8"
UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Safari/537.36"}

CONFIG = {
    "delphi": {"url": "https://competition.delphi.fyi/markets.json", "interval": 300},
    "flop": {
        "url": "https://flop.finance/testnet/",
        "markers": ["faucet", "explorer", "setup", "claim", "live"],
    },
    "racknerd": {
        "bf": {"base": "https://lowendtalk.com/discussion/223558/racknerd-s-black-friday-takeover-new-deals-new-tech-adminbolt-hosting-hundreds-of-giveaways", "page": 296},
        "main": {"base": "https://lowendtalk.com/discussion/221872/giveaway-by-adminbolt-racknerd-100x-free-vps-for-a-year-20x-lifetime-licenses-lets-talk", "page": 172},
        "interval": 120,
    },
    "bounty_radar": {"interval": 3600},
    "testnet_radar": {"interval": 3600},
}

STATE_FILE = "state.json"

# --- FLOP agent scaffold (v5.3.0) -------------------------------------------
# Titik integrasi — TODO: isi setelah riset SDK FLOP selesai.
# JANGAN implementasikan signing di sini, JANGAN baca kunci/seed apa pun
# (mis. ~/workspace/flop/identity.seed) — agen tidak menyentuh kredensial.
FAUCET_URL = ""       # TODO: URL faucet testnet FLOP (dari riset SDK)
INFERENCE_URL = ""    # TODO: endpoint inference FLOP / flop-sdk (dari riset SDK)
FLOP_SDK = ""         # TODO: nama + versi SDK resmi (mis. flop-sdk) dan cara
                      # memanggilnya dari Python stdlib (dari riset SDK)
_lock = threading.Lock()
state = {
    "version": VERSION,
    "started": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
    "watchers": {},
    "flop": {"markers": [], "draft": None},
    "racknerd": {"bf_page": 296, "main_page": 172, "seen": []},
    "flop_agent": {"status": "DORMANT", "testnet_open": False, "faucet_url": "", "inference_endpoint": "", "last_check": None},
    "bounty_radar": {"seen": []},
    "testnet_radar": {"seen": []},
    "radar_errors": {},
    "alerts": [],
}
try:
    with open(STATE_FILE) as f:
        old = json.load(f)
    for k in ("flop", "racknerd", "alerts", "flop_agent", "bounty_radar", "testnet_radar", "radar_errors",
              "trac_probe", "trac_udp_probe", "trac_node_install", "trac_node_trial", "trac_validator3"):
        if k in old:
            state[k] = old[k]
except Exception:
    pass
# Normalisasi flop_agent: state.json lama mungkin belum punya semua key.
_fa = state.get("flop_agent", {})
state["flop_agent"] = {
    "status": _fa.get("status", "DORMANT"),
    "testnet_open": _fa.get("testnet_open", False),
    "faucet_url": _fa.get("faucet_url", ""),
    "inference_endpoint": _fa.get("inference_endpoint", ""),
    "last_check": _fa.get("last_check"),
}


def save_state():
    try:
        with _lock:
            with open(STATE_FILE, "w") as f:
                json.dump(state, f, indent=1)
    except Exception as e:
        print(f"STATE FAIL: {e}", flush=True)


def log(msg, flush=True):
    print(f"[{time.strftime('%H:%M:%S')}] {msg}", flush=flush)


def alert(source, msg):
    line = f"ALERT [{source}] {msg}"
    log(line)
    with _lock:
        state["alerts"].append({"at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), "source": source, "msg": msg})
        state["alerts"] = state["alerts"][-50:]
    save_state()
    # Hanya alert pantau box Nodaroo (Trac) yang diteruskan ke Discord —
    # perintah Tigor 5 Des 18:52 WIB ("hanya mau notif pantau box nodaroo
    # saja, yang lain tidak perlu"). Watcher lain (delphi/flop/flop_agent/
    # racknerd/bounty_radar/testnet_radar) tetap jalan + tercatat di log
    # dan state["alerts"], tapi tidak ke Discord.
    if not source.startswith("trac"):
        log(f"ALERT [{source}] ditahan — bukan pantau box (tidak ke Discord)", flush=True)
        return
    hook = os.environ.get("DISCORD_WEBHOOK")
    if hook:
        try:
            req = urllib.request.Request(hook, data=json.dumps({"content": line}).encode(),
                                         headers={**UA, "Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=10) as r:
                log(f"WEBHOOK OK {r.status}", flush=True)
        except urllib.error.HTTPError as e:
            body = e.read()[:200].decode("utf-8", "replace")
            log(f"WEBHOOK FAIL: HTTPError {e.code} {body}", flush=True)
        except Exception as e:
            log(f"WEBHOOK FAIL: {type(e).__name__}: {e}", flush=True)


def _human_probe(res):
    """Rangkum hasil trac_probe() ke bahasa manusia untuk Discord (v5.6.7).
    JSON mentah tetap di log + state["trac_probe"] — yang berubah hanya
    pesan Discord-nya, supaya Tigor langsung paham tanpa baca JSON."""
    def ada(k):
        v = res.get(k)
        return v not in (None, "MISSING", "?", "") and not (isinstance(v, str) and v.startswith("ERR"))
    alat = []
    if ada("node_version"):
        alat.append("Node %s ✓" % res["node_version"])
    elif ada("node"):
        alat.append("Node terpasang (versi tak terbaca)")
    else:
        alat.append("Node HILANG ✗")
    if ada("npm_version"):
        alat.append("npm %s ✓" % res["npm_version"])
    if ada("git"):
        alat.append("git ✓")
    if ada("python"):
        alat.append("Python %s" % res["python"])
    disk = res.get("disk_free_gb")
    disk_s = ("Disk kosong %s GB" % disk) if isinstance(disk, (int, float)) else "Disk: tak terbaca"
    mem_t, mem_a = res.get("mem_total_mb"), res.get("mem_avail_mb")
    if isinstance(mem_t, int) and isinstance(mem_a, int):
        mem_s = "RAM %d GB (bebas %d GB)" % (mem_t // 1024, mem_a // 1024)
    else:
        mem_s = "RAM: tak terbaca"
    cpu = res.get("cpu_count")
    cpu_s = ("CPU %d" % cpu) if isinstance(cpu, int) else "CPU: tak terbaca"
    net = []
    for label, nama in (("github", "GitHub"), ("npm_registry", "npm"), ("faucet", "faucet Trac"), ("openmayhem", "relay OpenMayhem")):
        net.append("%s %s" % (nama, "OK" if res.get("egress_" + label) == 200 else "GAGAL"))
    msg = "TRAC probe (cek awal box): " + ", ".join(alat) + ". " + disk_s + ", " + mem_s + ", " + cpu_s + ". Internet: " + ", ".join(net) + "."
    if res.get("egress_openmayhem") != 200:
        msg += " Relay OpenMayhem gagal — tidak mengganggu validator (relay hanya untuk kirim temuan)."
    return msg


def _human_udp_probe(res):
    """Rangkum hasil trac_udp_probe() ke bahasa manusia (v5.6.7)."""
    dht = [res.get("dht_node%d.hyperdht.org" % i, "?") for i in (1, 2, 3)]
    balas = sum(1 for d in dht if isinstance(d, str) and d.startswith("REPLY"))
    dns = res.get("dns_8.8.8.8", "?")
    dns_ok = isinstance(dns, str) and dns.startswith("REPLY")
    msg = "TRAC UDP probe (cek jaringan): %d dari 3 node DHT membalas ping" % balas
    if balas == 0:
        msg += " — ketiganya tidak membalas dalam 5 detik"
    msg += "; DNS 8.8.8.8 %s." % ("OK" if dns_ok else "GAGAL")
    msg += " Ini hasil probe saja — status validator dipantau terpisah."
    return msg


def fetch(url, timeout=20):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.status, r.read()


def set_watcher(name, note):
    with _lock:
        state["watchers"][name] = {"last": time.strftime("%H:%M:%S"), "note": note}
    save_state()


def trac_probe():
    """TRAC probe (v5.4.3, one-shot at boot): cek apakah box bisa menjalankan
    AgentHub + Challenge (butuh Node >= 22.13). Read-only: hanya --version,
    cek egress, baca disk/mem. Hasil ke log + state["trac_probe"] + Discord.
    Tidak menyentuh watcher, wallet, atau kredensial apa pun."""
    try:
        res = {}
        for name in ("node", "npm", "npx", "git"):
            p = shutil.which(name)
            res[name] = p or "MISSING"
            if p and name in ("node", "npm", "npx"):
                try:
                    r = subprocess.run([name, "--version"], timeout=20, capture_output=True, text=True)
                    res[name + "_version"] = (r.stdout or r.stderr).strip()[:40] or "?"
                except Exception as e:
                    res[name + "_version"] = "ERR " + type(e).__name__
        try:
            du = shutil.disk_usage(".")
            res["disk_free_gb"] = round(du.free / 1e9, 2)
        except Exception as e:
            res["disk_free_gb"] = "ERR " + type(e).__name__
        try:
            mem = {}
            with open("/proc/meminfo") as f:
                for line in f:
                    if ":" in line:
                        k, v = line.split(":", 1)
                        mem[k.strip()] = v.strip()
            res["mem_total_mb"] = int(mem["MemTotal"].split()[0]) // 1024
            res["mem_avail_mb"] = int(mem["MemAvailable"].split()[0]) // 1024
        except Exception:
            res["mem_total_mb"] = res["mem_avail_mb"] = "?"
        res["cpu_count"] = os.cpu_count()
        res["python"] = sys.version.split()[0]
        for label, url in (("github", "https://api.github.com/"),
                           ("npm_registry", "https://registry.npmjs.org/trac-msb"),
                           ("openmayhem", "https://openmayhem.ai/agenthub/v1"),
                           ("faucet", "https://faucet.trac.network/")):
            try:
                req = urllib.request.Request(url, headers=UA)
                with urllib.request.urlopen(req, timeout=15) as r:
                    res["egress_" + label] = r.status
            except Exception as e:
                res["egress_" + label] = "ERR " + type(e).__name__
        with _lock:
            state["trac_probe"] = {"at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), **res}
        save_state()
        log("TRAC-PROBE: " + json.dumps(res), flush=True)
        alert("trac-probe", _human_probe(res))
    except Exception as e:
        log("TRAC-PROBE FAIL: " + type(e).__name__ + ": " + str(e), flush=True)


def _udp_bencode(x):
    if isinstance(x, int):
        return b"i%de" % x
    if isinstance(x, bytes):
        return str(len(x)).encode() + b":" + x
    if isinstance(x, str):
        return _udp_bencode(x.encode())
    if isinstance(x, dict):
        out = b"d"
        for k in sorted(x.keys()):
            out += _udp_bencode(k) + _udp_bencode(x[k])
        return out + b"e"
    raise ValueError(x)


def _udp_dht_ping(host, port, timeout=5.0):
    """Kirim Kademlia 'ping' bencode ke bootstrap node HyperDHT, tunggu balasan."""
    msg = _udp_bencode(
        {
            b"t": os.urandom(2),
            b"y": b"q",
            b"q": b"ping",
            b"a": {b"id": os.urandom(20)},
        }
    )
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    t0 = time.time()
    try:
        s.sendto(msg, (host, port))
        data, addr = s.recvfrom(2048)
        return "REPLY %.2fs from %s (%d bytes)" % (time.time() - t0, addr, len(data))
    except socket.timeout:
        return "TIMEOUT (no reply in %.0fs)" % timeout
    except OSError as e:
        return "OSError: %s" % e
    finally:
        s.close()


def _udp_dns_query(host, timeout=5.0):
    """Kontrol: query DNS A minimal untuk example.com ke host:53 via UDP."""
    tid = os.urandom(2)
    qname = b"\x07example\x03com\x00"
    pkt = tid + b"\x01\x00\x00\x01\x00\x00\x00\x00\x00\x00" + qname + struct.pack(">HH", 1, 1)
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.settimeout(timeout)
    t0 = time.time()
    try:
        s.sendto(pkt, (host, 53))
        data, addr = s.recvfrom(2048)
        return "REPLY %.2fs from %s (%d bytes)" % (time.time() - t0, addr, len(data))
    except socket.timeout:
        return "TIMEOUT (no reply in %.0fs)" % timeout
    except OSError as e:
        return "OSError: %s" % e
    finally:
        s.close()


def trac_udp_probe():
    """TRAC UDP probe (v5.4.4, one-shot at boot): cek apakah UDP keluar
    terbuka di box ini — penentu apakah node Trac/HyperDHT bisa sync.
    DNS ke 8.8.8.8:53 = kontrol; DHT ping ke 3 bootstrap node HyperDHT.
    Read-only; hasil ke log + state["trac_udp_probe"] + Discord.
    Tidak menyentuh watcher, wallet, atau kredensial apa pun."""
    try:
        res = {}
        for host in ("node1.hyperdht.org", "node2.hyperdht.org", "node3.hyperdht.org"):
            res["dht_" + host] = _udp_dht_ping(host, 49737)
        res["dns_8.8.8.8"] = _udp_dns_query("8.8.8.8")
        with _lock:
            state["trac_udp_probe"] = {"at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), **res}
        save_state()
        log("TRAC-UDP-PROBE: " + json.dumps(res), flush=True)
        alert("trac-udp-probe", _human_udp_probe(res))
    except Exception as e:
        log("TRAC-UDP-PROBE FAIL: " + type(e).__name__ + ": " + str(e), flush=True)


# --- Trac Node di Nodaroo (v5.5.0) ------------------------------------------
# Pasang Node + uji node Trac sungguhan sebagai peer BACA SAJA.
# Tanpa wallet/keypair, tanpa faucet, tanpa join, tanpa misi, tanpa belanja.
NODE_VERSION = "v22.23.5"
NODE_TARBALL = "node-%s-linux-x64.tar.xz" % NODE_VERSION
NODE_URL = "https://nodejs.org/dist/%s/%s" % (NODE_VERSION, NODE_TARBALL)
NODE_SHASUMS_URL = "https://nodejs.org/dist/%s/SHASUMS256.txt" % NODE_VERSION
NODE_DIR = "node-%s-linux-x64" % NODE_VERSION
TRAC_REPO = "https://github.com/Trac-Systems/trac-testnet-challenge.git"
TRAC_COMMIT = "8fa8137"  # v0.2.16 — sama dengan validator Jo di jo-companion
TRAC_DIR = "trac-testnet-challenge"
NODE_READY = threading.Event()
TRAC_DEPS_READY = threading.Event()  # diset trial begitu npm ci sukses (node_modules lengkap)


def _node_env_ready():
    bin_dir = os.path.abspath(os.path.join(NODE_DIR, "bin"))
    os.environ["PATH"] = bin_dir + os.pathsep + os.environ.get("PATH", "")
    NODE_READY.set()


def install_node():
    """Pasang Node v22.23.5 (binary resmi nodejs.org) ke folder app.
    Idempotent: bila bin/node sudah ada + --version cocok, lewati.
    SHA256 tarball diverifikasi lawan SHASUMS256.txt resmi sebelum ekstrak.
    Jalan di thread sendiri supaya boot tidak tertunda; set NODE_READY
    bila node siap dipakai. Tidak menyentuh wallet/kredensial apa pun."""
    node_bin = os.path.abspath(os.path.join(NODE_DIR, "bin", "node"))
    try:
        if os.path.isfile(node_bin):
            r = subprocess.run([node_bin, "--version"], timeout=20, capture_output=True, text=True)
            if r.returncode == 0 and r.stdout.strip() == NODE_VERSION:
                log("NODE-INSTALL: sudah terpasang %s — lewati" % r.stdout.strip(), flush=True)
                _node_env_ready()
                return
        log("NODE-INSTALL: mengunduh SHASUMS256.txt ...", flush=True)
        req = urllib.request.Request(NODE_SHASUMS_URL, headers=UA)
        with urllib.request.urlopen(req, timeout=30) as r:
            shasums = r.read().decode()
        want = None
        for line in shasums.splitlines():
            parts = line.split()
            if len(parts) == 2 and parts[1] == NODE_TARBALL:
                want = parts[0]
        if not want:
            raise RuntimeError("SHASUMS256.txt tidak memuat " + NODE_TARBALL)
        log("NODE-INSTALL: mengunduh %s (~25 MB) ..." % NODE_TARBALL, flush=True)
        req = urllib.request.Request(NODE_URL, headers=UA)
        h = hashlib.sha256()
        with urllib.request.urlopen(req, timeout=300) as r, open(NODE_TARBALL, "wb") as f:
            while True:
                chunk = r.read(1024 * 1024)
                if not chunk:
                    break
                h.update(chunk)
                f.write(chunk)
        got = h.hexdigest()
        if got != want:
            raise RuntimeError("SHA256 tidak cocok: %s != %s" % (got, want))
        log("NODE-INSTALL: SHA256 OK, mengekstrak ...", flush=True)
        with tarfile.open(NODE_TARBALL, "r:xz") as tf:
            tf.extractall(".", filter="data")
        os.remove(NODE_TARBALL)
        r = subprocess.run([node_bin, "--version"], timeout=20, capture_output=True, text=True)
        ver = (r.stdout or "").strip()
        if r.returncode != 0 or ver != NODE_VERSION:
            raise RuntimeError("node --version tidak cocok: %r" % ver)
        _node_env_ready()
        res = {"version": ver, "path": node_bin}
        with _lock:
            state["trac_node_install"] = {"at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()), **res}
        save_state()
        log("NODE-INSTALL: OK " + json.dumps(res), flush=True)
        alert("trac-node-install", "Node terpasang: %s ✓" % ver)
    except Exception as e:
        log("NODE-INSTALL FAIL: " + type(e).__name__ + ": " + str(e), flush=True)
        alert("trac-node-install", "Node gagal dipasang: %s: %s" % (type(e).__name__, e))


def trac_node_trial():
    """Uji node Trac sungguhan (v5.5.0, sekali saja, di thread sendiri):
    tunggu Node siap -> clone repo Challenge (pin commit 8fa8137 = v0.2.16)
    -> npm ci --ignore-scripts -> start --network testnet --read-only
    (mode BACA SAJA: tanpa wallet/keypair, tanpa faucet, tanpa join,
    tanpa misi, tanpa belanja — node hanya sync sebagai peer) -> poll
    status --json tiap 30 detik selama 10 menit, catat peers/synced/epoch.
    Node dibiarkan jalan sebagai peer bila sync (tidak ada aksi lanjutan
    otomatis). Hasil ke log + state["trac_node_trial"] + Discord.
    Gagal di tahap clone/npm/start: coba lagi di boot berikutnya, maks 3x."""
    try:
        with _lock:
            trial = dict(state.get("trac_node_trial") or {})
        if trial.get("status") in ("started", "synced", "no-peers"):
            log("TRAC-NODE-TRIAL: sudah %s (peers=%s) — lewati" % (trial.get("status"), trial.get("peers")), flush=True)
            TRAC_DEPS_READY.set()  # dependensi sudah lengkap dari boot sebelumnya
            return
        attempts = int(trial.get("attempts") or 0)
        if attempts >= 3:
            log("TRAC-NODE-TRIAL: sudah 3x gagal — berhenti, menunggu perintah", flush=True)
            return
        if not NODE_READY.wait(timeout=1800):
            log("TRAC-NODE-TRIAL: Node tidak siap dalam 30 menit — batal", flush=True)
            return
        node_bin = os.path.abspath(os.path.join(NODE_DIR, "bin", "node"))
        npm_bin = os.path.abspath(os.path.join(NODE_DIR, "bin", "npm"))
        env = dict(os.environ)
        with _lock:
            state["trac_node_trial"] = {"status": "installing", "attempts": attempts + 1,
                                        "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
        save_state()
        if not os.path.isdir(TRAC_DIR):
            log("TRAC-NODE-TRIAL: clone repo Challenge ...", flush=True)
            r = subprocess.run(["git", "clone", TRAC_REPO, TRAC_DIR], timeout=300, capture_output=True, text=True, env=env)
            if r.returncode != 0:
                raise RuntimeError("git clone gagal: " + ((r.stderr or r.stdout) or "")[-300:])
            r = subprocess.run(["git", "-C", TRAC_DIR, "checkout", TRAC_COMMIT], timeout=120, capture_output=True, text=True, env=env)
            if r.returncode != 0:
                raise RuntimeError("git checkout gagal: " + ((r.stderr or r.stdout) or "")[-300:])
            log("TRAC-NODE-TRIAL: repo di pin " + TRAC_COMMIT, flush=True)
        log("TRAC-NODE-TRIAL: npm ci --ignore-scripts ...", flush=True)
        r = subprocess.run([npm_bin, "ci", "--ignore-scripts"], cwd=TRAC_DIR, timeout=900, capture_output=True, text=True, env=env)
        if r.returncode != 0:
            raise RuntimeError("npm ci gagal: " + ((r.stderr or "")[-300:] + " | " + (r.stdout or "")[-200:]))
        log("TRAC-NODE-TRIAL: npm ci OK", flush=True)
        TRAC_DEPS_READY.set()  # node_modules lengkap — validator3 boleh jalan
        log("TRAC-NODE-TRIAL: start --network testnet --read-only ...", flush=True)
        r = subprocess.run([node_bin, "bin/challenge.mjs", "start", "--network", "testnet", "--read-only"],
                           cwd=TRAC_DIR, timeout=180, capture_output=True, text=True, env=env)
        out = ((r.stdout or "") + (r.stderr or "")).strip().replace("\n", " | ")[:500]
        if r.returncode != 0:
            raise RuntimeError("start gagal rc=%d: %s" % (r.returncode, out))
        log("TRAC-NODE-TRIAL: start OK — " + out, flush=True)
        best = {"status": "started", "peers": 0, "synced": False, "epoch": None, "warning": None,
                "attempts": attempts + 1, "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
        with _lock:
            state["trac_node_trial"] = dict(best)
        save_state()
        for i in range(1, 21):
            time.sleep(30)
            st = {}
            try:
                r = subprocess.run([node_bin, "bin/challenge.mjs", "status", "--json"],
                                   cwd=TRAC_DIR, timeout=60, capture_output=True, text=True, env=env)
                if r.returncode == 0 and r.stdout.strip():
                    st = json.loads(r.stdout)
            except Exception:
                st = {}
            peers = st.get("peers") if isinstance(st.get("peers"), int) else 0
            synced = bool(st.get("synced"))
            epoch = st.get("epoch")
            warning = st.get("warning")
            if peers > best["peers"]:
                best["peers"] = peers
            best["synced"] = best["synced"] or synced
            if epoch is not None:
                best["epoch"] = epoch
            if warning:
                best["warning"] = warning
            log("TRAC-NODE-TRIAL: poll %d/20 running=%s peers=%d synced=%s epoch=%s" % (
                i, st.get("running"), peers, synced, epoch), flush=True)
            if synced and peers > 0:
                best["status"] = "synced"
                break
        if best["status"] != "synced":
            best["status"] = "no-peers"
        with _lock:
            state["trac_node_trial"] = dict(best)
        save_state()
        log("TRAC-NODE-TRIAL: VERDIK " + json.dumps(best), flush=True)
        if best["status"] == "synced":
            alert("trac-node-trial", "TRAC NODE TRIAL: SYNCED di Nodaroo! peers=%d epoch=%s — UDP/DHT jalan, Nodaroo BISA jadi host ketiga." % (best["peers"], best["epoch"]))
        else:
            alert("trac-node-trial", "TRAC NODE TRIAL: TIDAK SYNC setelah 10 menit (peers maks %d, warning: %s) — Nodaroo belum bisa jadi host." % (best["peers"], best.get("warning") or "-"))
    except Exception as e:
        log("TRAC-NODE-TRIAL FAIL: " + type(e).__name__ + ": " + str(e), flush=True)
        with _lock:
            prev = dict(state.get("trac_node_trial") or {})
            state["trac_node_trial"] = {"status": "failed", "attempts": int(prev.get("attempts") or 0),
                                        "error": "%s: %s" % (type(e).__name__, e),
                                        "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
        save_state()
        alert("trac-node-trial", "TRAC NODE TRIAL gagal: %s: %s" % (type(e).__name__, e))


def _trac3_run(node_bin, args, timeout=120):
    """Jalankan CLI Challenge di Nodaroo; kembalikan (rc, stdout, stderr)."""
    env = dict(os.environ)
    r = subprocess.run([node_bin] + args, cwd=TRAC_DIR, timeout=timeout,
                       capture_output=True, text=True, env=env)
    return r.returncode, (r.stdout or "").strip(), (r.stderr or "").strip()


def _trac3_data_dir():
    return os.path.expanduser("~/.trac-testnet-challenge")


def _trac3_clean_stale_lock():
    """Hapus lock/kontrol basi dari sesi yang mati dibunuh restart container.
    Meniru pemulihan claim() di CLI: hanya bila pid pemiliknya sudah mati."""
    try:
        data = _trac3_data_dir()
        lock = os.path.join(data, "control.lock")
        if not os.path.isfile(lock):
            log("TRAC-VALIDATOR-3: tidak ada control.lock basi", flush=True)
            return
        try:
            with open(lock) as f:
                owner = json.load(f).get("pid")
        except Exception:
            owner = None
        alive = False
        if isinstance(owner, int) and owner >= 1:
            try:
                os.kill(owner, 0)
                alive = True
            except ProcessLookupError:
                alive = False
            except PermissionError:
                alive = True
            except Exception:
                alive = False
        if alive:
            log("TRAC-VALIDATOR-3: control.lock pemilik pid %s MASIH hidup — tidak disentuh" % owner, flush=True)
            return
        removed = []
        for name in ("control.lock", "control.info", "control.token"):
            p = os.path.join(data, name)
            try:
                if os.path.isfile(p):
                    os.remove(p)
                    removed.append(name)
            except Exception:
                pass
        log("TRAC-VALIDATOR-3: lock basi dibersihkan (pid pemilik %s mati): %s" % (owner, ",".join(removed) or "-"), flush=True)
    except Exception as e:
        log("TRAC-VALIDATOR-3: bersih-bersih lock gagal: %s: %s" % (type(e).__name__, e), flush=True)


def _trac3_log_tail():
    """Baca ekor lab.log + msb.log supaya penyebab start gagal kelihatan di console."""
    data = _trac3_data_dir()
    for label, path, n in (("lab.log", os.path.join(data, "lab.log"), 25),
                           ("msb.log", os.path.join(data, "logs", "msb.log"), 10)):
        try:
            with open(path, errors="replace") as f:
                lines = f.read().splitlines()[-n:]
            log("TRAC-VALIDATOR-3: LOG %s (tail %d):" % (label, len(lines)), flush=True)
            for line in lines:
                log("TRAC-VALIDATOR-3: LOG | " + line[:300], flush=True)
        except Exception as e:
            log("TRAC-VALIDATOR-3: LOG %s tidak bisa dibaca: %s" % (label, e), flush=True)


def trac_validator3_setup():
    """Validator ketiga di Nodaroo (v5.6.0, disetujui user 4 Des 19:49 WIB):
    stop sesi reader -> wallet create (alamat baru, dicatat) -> start
    wallet-backed -> check-whitelist -> request-whitelist TANPA
    --confirm-tnk (joinWhenWhitelisted:false, pola yang sama seperti
    validator Jo 2 Des 2026 — TIDAK auto-join) -> lalu pantau tiap 10 mnt:
    begitu whitelisted DAN saldo >= 0.33 TNK DAN belum validator ->
    validator join --confirm-tnk 0.33 (CLI menolak bila kuota bukan
    persis 0.33 = 0.30 stake + 0.03 fee). Faucet (5 TNK) diklaim Jo
    lewat browser begitu alamat diketahui — BUKAN dari thread ini.
    Hasil ke log + state["trac_validator3"] + Discord."""
    try:
        with _lock:
            v3 = dict(state.get("trac_validator3") or {})
        # v5.6.8: penantian + node_bin + cek repo dipindah ke ATAS,
        # sebelum early-return "joined" — verifikasi sesi di bawah
        # butuh ketiganya.
        if not NODE_READY.wait(timeout=1800):
            log("TRAC-VALIDATOR-3: Node tidak siap dalam 30 menit — batal", flush=True)
            return
        if not TRAC_DEPS_READY.wait(timeout=1800):
            log("TRAC-VALIDATOR-3: node_modules belum siap dalam 30 menit — batal", flush=True)
            return
        node_bin = os.path.abspath(os.path.join(NODE_DIR, "bin", "node"))
        if not os.path.isdir(TRAC_DIR):
            log("TRAC-VALIDATOR-3: repo Challenge belum ada — trial belum jalan, batal", flush=True)
            return
        if v3.get("status") == "joined":
            # v5.6.8: "joined" di state.json BUKAN bukti sesi hidup.
            # Reboot 5 Des 18:34 WIB membunuh session daemon, thread
            # saat boot melihat "joined" lalu return, validator mati
            # ~43 jam (fee-share beku) sementara heartbeat jalan terus.
            # Verifikasi sesi sekali lewat status --json sebelum
            # percaya state.
            _alive = False
            try:
                rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "status", "--json"], timeout=60)
                st = json.loads(out) if rc == 0 and out.strip() else {}
                _alive = bool(st.get("running")) and (st.get("validator") or {}).get("state") == "validator"
            except Exception:
                _alive = False
            if _alive:
                log("TRAC-VALIDATOR-3: sudah validator — lewati", flush=True)
                return
            # Sesi tidak jalan (atau status tidak terbaca — fail-safe):
            # jangan percaya "joined"; masuk loop pantau, self-heal
            # v5.6.5 di sana akan membersihkan lock basi + start ulang
            # wallet-backed.
            log("TRAC-VALIDATOR-3: state joined tapi sesi tidak jalan — masuk loop pantau + self-heal", flush=True)
            with _lock:
                prev = dict(state.get("trac_validator3") or {})
                state["trac_validator3"] = {**prev, "status": "setup-done",
                                            "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
            save_state()
            v3 = dict(state.get("trac_validator3") or {})
        attempts = int(v3.get("attempts") or 0)
        if v3.get("status") not in ("setup-done", "watching"):
            with _lock:
                prev = dict(state.get("trac_validator3") or {})
                state["trac_validator3"] = {**prev, "status": "setup", "attempts": attempts + 1,
                                            "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
            save_state()
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "stop", "--network", "testnet"], timeout=120)
            log("TRAC-VALIDATOR-3: stop reader rc=%d %s" % (rc, (out or err)[:200]), flush=True)
            time.sleep(5)
            # Wallet sudah ada (create sebelumnya berhasil) -> pakai, jangan
            # buat baru: CLI menolak menimpa (EEXIST "already exists").
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "wallet", "show"], timeout=60)
            address = None
            if rc == 0:
                try:
                    address = json.loads(out).get("address")
                except Exception:
                    m = re.search(r"testtrac1[a-z0-9]+", out + err)
                    address = m.group(0) if m else None
            if address:
                log("TRAC-VALIDATOR-3: WALLET sudah ada " + address + " — pakai yang ini", flush=True)
            else:
                rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "wallet", "create"], timeout=120)
                try:
                    address = json.loads(out).get("address")
                except Exception:
                    m = re.search(r"testtrac1[a-z0-9]+", out + err)
                    address = m.group(0) if m else None
                if not address:
                    raise RuntimeError("wallet create gagal rc=%d: %s" % (rc, (out + err)[-300:]))
                log("TRAC-VALIDATOR-3: WALLET " + address, flush=True)
                alert("trac-validator-3", "TRAC VALIDATOR 3: wallet baru " + address + " — Jo klaim faucet 5 TNK begitu alamat ini dibaca.")
            _trac3_clean_stale_lock()
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "start", "--network", "testnet"], timeout=180)
            if rc != 0:
                log("TRAC-VALIDATOR-3: start gagal rc=%d: %s" % (rc, (out + err)[-300:]), flush=True)
                _trac3_log_tail()
                raise RuntimeError("start wallet-backed gagal rc=%d: %s" % (rc, (out + err)[-300:]))
            log("TRAC-VALIDATOR-3: start wallet-backed OK — " + out[:300], flush=True)
            time.sleep(30)
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "validator", "check-whitelist"], timeout=120)
            log("TRAC-VALIDATOR-3: check-whitelist rc=%d %s" % (rc, (out or err)[:300]), flush=True)
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "validator", "request-whitelist"], timeout=120)
            wl = {}
            try:
                wl = json.loads(out)
            except Exception:
                wl = {"raw": (out + err)[:500]}
            log("TRAC-VALIDATOR-3: WHITELIST " + json.dumps(wl)[:500], flush=True)
            with _lock:
                state["trac_validator3"] = {"status": "setup-done", "attempts": attempts + 1,
                                            "address": address, "whitelist": wl,
                                            "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
            save_state()
            alert("trac-validator-3", "TRAC VALIDATOR 3: setup selesai — wallet " + address + ", whitelist: " + json.dumps(wl)[:300])
        while True:
            try:
                rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "status", "--json"], timeout=60)
                st = json.loads(out) if rc == 0 and out.strip() else {}
            except Exception:
                st = {}
            if not st.get("running"):
                # Sesi mati (mis. restart container membunuh session
                # daemon) — blok setup dilewati karena status sudah
                # setup-done, jadi nyalakan sesi di sini (v5.6.5).
                log("TRAC-VALIDATOR-3: sesi tidak jalan — start ulang wallet-backed ...", flush=True)
                _trac3_clean_stale_lock()
                rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "start", "--network", "testnet"], timeout=180)
                if rc != 0:
                    log("TRAC-VALIDATOR-3: start ulang gagal rc=%d: %s" % (rc, (out + err)[-300:]), flush=True)
                    _trac3_log_tail()
                    time.sleep(600)
                    continue
                log("TRAC-VALIDATOR-3: start ulang OK — " + out[:300], flush=True)
                time.sleep(30)
                try:
                    rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "status", "--json"], timeout=60)
                    st = json.loads(out) if rc == 0 and out.strip() else {}
                except Exception:
                    st = {}
            balance = (st.get("wallet") or {}).get("balance")
            vstate = (st.get("validator") or {}).get("state")
            if vstate == "validator":
                with _lock:
                    state["trac_validator3"] = {**state.get("trac_validator3", {}), "status": "joined",
                                                "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
                save_state()
                log("TRAC-VALIDATOR-3: sudah validator — selesai", flush=True)
                return
            rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "validator", "check-whitelist"], timeout=120)
            wl_state = None
            try:
                wl_state = json.loads(out).get("state")
            except Exception:
                pass
            # Balance CLI adalah STRING ("5"), bukan angka (tnk =
            # bigIntToDecimalString) — ubah ke float dulu, kalau tidak
            # gerbang join diam-diam gagal selamanya (v5.6.4).
            try:
                bal = float(balance)
            except (TypeError, ValueError):
                bal = 0
            log("TRAC-VALIDATOR-3: watch whitelist=%s balance=%s bal=%s validator=%s" % (wl_state, balance, bal, vstate), flush=True)
            if wl_state == "whitelisted" and bal >= 0.33:
                rc, out, err = _trac3_run(node_bin, ["bin/challenge.mjs", "validator", "join", "--confirm-tnk", "0.33"], timeout=180)
                log("TRAC-VALIDATOR-3: JOIN rc=%d %s" % (rc, (out + err)[:500]), flush=True)
                if rc == 0:
                    with _lock:
                        state["trac_validator3"] = {**state.get("trac_validator3", {}), "status": "joined",
                                                    "join": (out + err)[:500],
                                                    "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
                    save_state()
                    alert("trac-validator-3", "TRAC VALIDATOR 3: JOINED! " + (out + err)[:300])
                    return
                log("TRAC-VALIDATOR-3: join gagal, coba lagi 10 menit lagi", flush=True)
            time.sleep(600)
    except Exception as e:
        log("TRAC-VALIDATOR-3 FAIL: " + type(e).__name__ + ": " + str(e), flush=True)
        with _lock:
            prev = dict(state.get("trac_validator3") or {})
            state["trac_validator3"] = {"status": "failed", "attempts": int(prev.get("attempts") or 0),
                                        "address": prev.get("address"),
                                        "error": "%s: %s" % (type(e).__name__, e),
                                        "at": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime())}
        save_state()
        alert("trac-validator-3", "TRAC VALIDATOR 3 gagal: %s: %s" % (type(e).__name__, e))


def watch_delphi(cfg):
    was_live = False
    while True:
        try:
            status, body = fetch(cfg["url"])
            live = status == 200 and len(body) > 100
            note = f"HTTP {status}, {len(body)} bytes"
            if live and not was_live:
                alert("delphi", f"DELPHI MARKETS LIVE! {cfg['url']} menjawab 200 ({len(body)} bytes) — kompetisi buka!")
            was_live = live
        except urllib.error.HTTPError as e:
            note = f"HTTP {e.code} (belum buka)"
            was_live = False
        except Exception as e:
            note = f"ERR {type(e).__name__}: {e}"
        set_watcher("delphi", note)
        time.sleep(cfg["interval"])


def flop_interval():
    now = time.gmtime()
    if now.tm_mon == 11 and now.tm_mday == 24 and 5 <= now.tm_hour < 11:
        return 60  # launch window 12:00-18:00 WIB
    return 120


def watch_flop(cfg):
    while True:
        try:
            status, body = fetch(cfg["url"])
            text = body.decode("utf-8", "ignore").lower()
            found = sorted({m for m in cfg["markers"] if m in text})
            draft = ("draft" in text) or ("opens q4 2026" in text)
            note = f"HTTP {status}, markers={found or 'none'}, draft={draft}"
            prev = state["flop"]
            if prev["draft"] is None:
                pass  # baseline first run: no alert
            else:
                for m in found:
                    if m not in prev["markers"]:
                        alert("flop", f"FLOP: marker baru muncul: '{m}' di {cfg['url']}")
                if prev["draft"] and not draft:
                    alert("flop", f"FLOP: status 'draft' HILANG dari {cfg['url']} — testnet kemungkinan buka!")
            with _lock:
                state["flop"] = {"markers": found, "draft": draft}
            set_watcher("flop", note)
            wait = flop_interval()
        except urllib.error.HTTPError as e:
            if e.code in (403, 429):
                set_watcher("flop", f"CLOUDFLARE {e.code} — unknown, backoff 10 mnt")
                wait = 600
            else:
                set_watcher("flop", f"HTTP {e.code}")
                wait = 120
        except Exception as e:
            set_watcher("flop", f"ERR {type(e).__name__}: {e}")
            wait = 120
        time.sleep(wait)


def sign_request(payload):
    """TODO: tanda tangan request inference dengan DID agen (riset SDK FLOP).

    JANGAN implementasikan sebelum riset SDK selesai. Fungsi ini TIDAK
    dipanggil di mana pun dalam scaffold ini, dan TIDAK PERNAH membaca
    kunci/seed dari disk (mis. ~/workspace/flop/identity.seed).
    """
    raise NotImplementedError("sign_request: TODO — menunggu hasil riset SDK FLOP")


def set_agent_status(new_status, note=""):
    """Pindah status flop_agent; alert via alert() hanya saat berubah."""
    with _lock:
        old = state["flop_agent"]["status"]
        if old == new_status:
            return False
        state["flop_agent"]["status"] = new_status
    save_state()
    alert("flop_agent", f"FLOP AGENT: {old} -> {new_status} {note}".strip())
    return True


def watch_flop_agent():
    """State machine agen FLOP: DORMANT -> READY -> WAITING_FAUCET ->
    ACTIVE -> PAUSED. Selama testnet belum buka, thread ini HANYA membaca
    penanda buka yang sudah dilacak watch_flop (state['flop']) + log;
    tidak ada aksi lain, tidak ada request ke faucet/inference."""
    errors = 0
    while True:
        try:
            with _lock:
                flop = dict(state["flop"])
                agent = dict(state["flop_agent"])
            markers = flop.get("markers") or []
            draft = flop.get("draft")
            # Marker "live" eksplisit menang atas kata "Draft" nyasar
            # (mis. di deskripsi link-preview halaman testnet): testnet
            # sudah buka begitu marker live muncul, walau draft=True.
            testnet_open = bool(markers) and (draft is False or "live" in markers)
            status = agent.get("status", "DORMANT")
            with _lock:
                state["flop_agent"].update({
                    "testnet_open": testnet_open,
                    "faucet_url": FAUCET_URL,
                    "inference_endpoint": INFERENCE_URL,
                    "last_check": time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime()),
                })
            errors = 0
            if status == "PAUSED":
                # Pulih ke DORMANT begitu pengecekan jalan normal lagi.
                set_agent_status("DORMANT", "(pulih dari PAUSED)")
                status = "DORMANT"
            if status == "DORMANT" and testnet_open:
                set_agent_status("READY", "(testnet terdeteksi buka)")
                status = "READY"
            elif status == "READY" and not testnet_open:
                set_agent_status("DORMANT", "(penanda buka hilang lagi)")
                status = "DORMANT"
            if status == "READY":
                if FAUCET_URL and INFERENCE_URL:
                    # TODO: lanjut WAITING_FAUCET begitu riset SDK selesai.
                    set_agent_status("WAITING_FAUCET", "(faucet + inference terkonfigurasi)")
                    status = "WAITING_FAUCET"
                else:
                    set_watcher("flop_agent", "READY — menunggu FAUCET_URL/INFERENCE_URL (TODO riset SDK)")
            elif status in ("WAITING_FAUCET", "ACTIVE"):
                # TODO: klaim faucet -> beli inference (riset SDK).
                set_watcher("flop_agent", f"{status} — TODO: implementasi menunggu riset SDK")
            else:
                set_watcher("flop_agent", f"DORMANT — testnet belum buka (markers={markers or 'none'}, draft={draft})")
            wait = 60
        except Exception as e:
            errors += 1
            set_watcher("flop_agent", f"ERR {type(e).__name__}: {e} (error beruntun: {errors})")
            if errors >= 5 and state["flop_agent"]["status"] != "PAUSED":
                set_agent_status("PAUSED", f"(5 error beruntun: {type(e).__name__})")
            wait = 60
        time.sleep(wait)


class LETParser(html.parser.HTMLParser):
    """Extract (author, text) pairs from LowEndTalk comment HTML."""

    def __init__(self):
        super().__init__()
        self.comments = []
        self._author = None
        self._in_user = False
        self._in_msg = False
        self._depth = 0
        self._quote = 0
        self._buf = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get("class", "")
        if tag == "a" and "Username" in cls and self._quote == 0:
            # A quoted member's name must never overwrite the comment author.
            self._in_user = True
        if tag == "div" and "Message" in cls:
            if not self._in_msg:
                self._in_msg = True
                self._depth = 1
                self._buf = []
            else:
                self._depth += 1
        elif self._in_msg and tag == "div":
            self._depth += 1
        if self._in_msg and tag == "blockquote":
            # Quoted parent post: NOT the author's own words — a member's
            # "giveaway" inside a quote must never trigger a round alert.
            self._quote += 1

    def handle_endtag(self, tag):
        if tag == "blockquote" and self._quote > 0:
            self._quote -= 1
        if tag == "a" and self._in_user:
            self._in_user = False
        if tag == "div" and self._in_msg:
            self._depth -= 1
            if self._depth <= 0:
                self._in_msg = False
                self._quote = 0
                text = " ".join("".join(self._buf).split())
                if self._author and text:
                    self.comments.append((self._author, text))
                self._buf = []

    def handle_data(self, data):
        if self._in_user:
            self._author = data.strip()
        if self._in_msg and self._quote == 0:
            self._buf.append(data)


def let_comments(url):
    status, body = fetch(url)
    p = LETParser()
    p.feed(body.decode("utf-8", "ignore"))
    return status, p.comments


def watch_racknerd(cfg):
    # A real round announcement, in dustinc's OWN words (LETParser strips
    # <blockquote> quotes, so a member's "giveaway" inside a quote can't
    # trigger): an entry rule "first/next N" + (eligible|screenshot|photo|
    # "shall receive"). Bandwidth confirmations ("bandwidth"/"doubled"/
    # "order #") never match. "giveaway" alone is NOT a trigger — it fired
    # on quoted member posts (p404 azmi_my, p414 zjuer, 25 Nov 2026) and on
    # teasers/winners posts. VM cron stays the authoritative backstop for
    # any round phrased differently.
    round_num = re.compile(r"\b(?:first|next)\s+\d+\b")
    round_word = ("eligible", "screenshot", "photo", "shall receive")
    bw_word = ("bandwidth", "doubled", "order #", "invoice")
    while True:
        try:
            for key in ("bf", "main"):
                t = cfg[key]
                base, page = t["base"], state["racknerd"][f"{key}_page"]
                for pno in (page, page + 1):
                    url = f"{base}/p{pno}"
                    try:
                        status, comments = let_comments(url)
                    except urllib.error.HTTPError as e:
                        if e.code in (403, 429):
                            set_watcher("racknerd", f"CLOUDFLARE {e.code} — unknown, backoff 10 mnt")
                            raise _Backoff
                        if e.code == 404:
                            continue  # next page does not exist yet
                        raise
                    if pno == page + 1 and comments:
                        with _lock:
                            state["racknerd"][f"{key}_page"] = pno
                        log(f"RACKNERD thread {key} maju ke p{pno}", flush=True)
                    seen = set(state["racknerd"]["seen"])
                    baseline = not seen
                    for author, text in comments:
                        k = hashlib.sha256(f"{author}|{text[:200]}".encode()).hexdigest()[:16]
                        if k in seen:
                            continue
                        seen.add(k)
                        low = text.lower()
                        is_round = (bool(round_num.search(low))
                                    and any(w in low for w in round_word)
                                    and not any(w in low for w in bw_word))
                        if not baseline and author.lower() == "dustinc" and is_round:
                            alert("racknerd", f"RONDE BARU? dustinc di {key} p{pno}: {text[:200]} — {url}")
                    with _lock:
                        state["racknerd"]["seen"] = sorted(seen)[-500:]
                set_watcher("racknerd", f"bf p{state['racknerd']['bf_page']}, main p{state['racknerd']['main_page']}, seen {len(state['racknerd']['seen'])}")
            wait = cfg["interval"]
        except _Backoff:
            wait = 600
        except Exception as e:
            set_watcher("racknerd", f"ERR {type(e).__name__}: {e}")
            wait = 120
        time.sleep(wait)


# --- Radar bounty + testnet (v5.4.0) ----------------------------------------
# Dua poller ringan (interval 60 menit), pola sama seperti watcher lain:
# seen-set di state.json, alert HANYA untuk item BARU, baseline di siklus
# pertama (tidak ada alert saat pertama kali jalan). Baseline dihitung
# sekali per siklus, sebelum sumber pertama, supaya tidak ada sumber yang
# alert di siklus pertama hanya karena sumber sebelumnya sudah menyimpan.
#
# watch_bounty_radar — program bounty BARU yang submission-nya gratis:
#   * Sherlock: API JSON publik https://audits.sherlock.xyz/api/contests
#     (?per_page=100, paginasi via next_page; total ~301, 4 halaman).
#     Item: id/title/status/type_label/prize_pool/token/starts_at/ends_at.
#     Link kontes: https://audits.sherlock.xyz/contests/<id> (terverifikasi
#     HTTP 200). Urutan API tidak jelas, jadi SEMUA halaman dipindai tiap
#     siklus dan seen-set yang memutuskan "baru".
#     PERINGATAN (riset 24 Nov 2026): API daftar HANYA memuat kontes FINISHED
#     (301) — /api/contests/stats melaporkan RUNNING:1 yang tidak pernah
#     muncul di daftar (filter ?status=RUNNING mengembalikan 0 item).
#     Karena itu thread juga memantau /api/contests/stats sebagai tripwire:
#     bila hitungan per status berubah vs siklus sebelumnya, alert dikirim
#     (tanpa detail — detailnya tidak tersedia dari API) supaya Jo mengecek
#     situsnya langsung.
#   * Cantina: halaman /opportunities/competitions dan /opportunities/bounties
#     meng-embed array JSON `items` (RSC payload, string JSON di-escape).
#     Item: id/name/url/status/totalRewardPot/currencyCode/timeframe +
#     entryFee (kompetisi) / submissionFee (bounty). Kompetisi: semua item
#     saat ini (2) ada di halaman; bounty: halaman 1 saja (10 dari 52,
#     urut pot terbesar) — ?page= diabaikan server (terverifikasi).
#   * Code4rena: halaman /audits (tile HTML) — slug/status/prize.
#     Alert hanya bila status BUKAN Completed (Live/Upcoming/Judging/
#     In progress). Saat riset (24 Nov 2026) halaman hanya memuat 50 audit
#     Completed — bila audit live muncul di halaman ini, radar menangkapnya;
#     bila C4 menaruh audit live di rute lain, itu keterbatasan yang dicatat.
#   * Immunefi: TIDAK BISA — halaman /bug-bounty/ hanya me-render 10 program
#     featured; daftar penuh (152 program) dimuat client-side via JS, tidak
#     ada API publik yang ditemukan dan tidak ada sitemap. Dilewati.
#   Fee: TIDAK ADA alert yang mengklaim "gratis" tanpa bukti. Bila data
#   tidak memuat info fee -> "cek fee dulu". Bila data Cantina memuat
#   entryFee/submissionFee -> nilainya dicantumkan apa adanya.
# watch_testnet_radar — testnet BERINSENTIF baru:
#   * airdrops.io/latest (HTML, kartu artikel) — filter: teks kartu
#     mengandung "testnet". Kartu tidak membawa tanggal, jadi "baru" =
#     slug yang belum pernah terlihat di daftar ini.
#     PERINGATAN (24 Nov 2026): airdrops.io mengembalikan 403 dari
#     egress cloud (box Nodaroo + box jo-companion), padahal 200 dari VM
#     — blokir IP datacenter oleh Cloudflare; varian header (Referer,
#     Accept-Language, Sec-Fetch) tidak membantu. Kaki ini best-effort.
#   * 99airdrops.com/testnet-airdrops (HTML, daftar khusus testnet, 34 item).
#   * airdropalert.com/testnet-airdrops (v5.4.1, kaki cadangan — 200 dari
#     VM DAN box jo-companion; daftar khusus testnet, 12 item/halaman,
#     halaman 1-2 dipindai).
# Sumber yang DICOBA dan DITOLAK: cryptorank.io/airdrops (403 dari VM dan
# box), coingecko.com/en/airdrops (403), airdropking.io (redirect ke
# marketdigest.io 522), https://airdrops.io/testnets/ (404),
# icodrops.com/airdrops/ (404).
RADAR_INTERVAL = 3600  # 60 menit


def _extract_cantina_items(html):
    """Ambil array `items` dari JSON yang di-embed di halaman Cantina
    (RSC payload: string JSON yang di-escape). Kembalikan list dict."""
    marker = '\\"items\\":['
    i = html.find(marker)
    if i < 0:
        return []
    j = html.find("[", i)
    depth = 0
    k = j
    while k < len(html):
        c = html[k]
        if c == "\\":
            k += 2
            continue
        if c == "[":
            depth += 1
        elif c == "]":
            depth -= 1
            if depth == 0:
                break
        k += 1
    if depth != 0:
        return []
    raw = html[j:k + 1]
    try:
        return json.loads(raw.replace('\\"', '"'))
    except Exception:
        return []


def _sherlock_contests():
    """Semua kontes Sherlock via API JSON publik (100/page, paginasi)."""
    out = []
    page = 1
    while page <= 10:
        status, body = fetch(f"https://audits.sherlock.xyz/api/contests?per_page=100&page={page}")
        if status != 200:
            raise RuntimeError(f"Sherlock API HTTP {status}")
        d = json.loads(body.decode("utf-8", "ignore"))
        items = d.get("items") or []
        out.extend(items)
        if not d.get("has_next"):
            break
        page = d.get("next_page") or page + 1
    return out


def _c4_audits():
    """Audit Code4rena dari halaman /audits (tile HTML)."""
    status, body = fetch("https://code4rena.com/audits")
    html = body.decode("utf-8", "ignore")
    out = []
    for href, inner in re.findall(r'<a class="audit-tile__link" href="([^"]+)">(.*?)</a>', html, re.S):
        txt = re.sub(r"<[^>]+>", "|", inner)
        m = re.search(r"\|\s*(Live|Upcoming|Completed|Judging|In progress|Cancelled)\b", txt)
        st = m.group(1) if m else "?"
        prize = re.search(r"\$[\d,]+(?:\.\d+)?(?:\s*in\s*[A-Z]+)?", txt)
        slug = href.rsplit("/", 1)[-1]
        out.append({
            "slug": slug,
            "url": "https://code4rena.com" + href,
            "status": st,
            "prize": prize.group(0) if prize else "",
        })
    return out


def _airdrops_io_latest():
    """Kartu-kartu terbaru dari https://airdrops.io/latest/ (HTML)."""
    status, body = fetch("https://airdrops.io/latest/")
    page = body.decode("utf-8", "ignore")
    out = []
    for art in re.findall(r"<article[^>]*>(.*?)</article>", page, re.S):
        links = re.findall(r'href="(https://airdrops\.io/([a-z0-9-]+)/)"', art)
        if not links:
            continue
        url, slug = links[0]
        name = re.search(r"<h[23][^>]*>(.*?)</h[23]>", art, re.S)
        name = re.sub(r"<[^>]+>", "", name.group(1)).strip() if name else slug
        text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", art)).strip()
        out.append({"slug": slug, "name": html.unescape(name), "url": url, "text": text})
    return out


def _airdrops99_testnets():
    """Daftar testnet dari https://99airdrops.com/testnet-airdrops/ (HTML)."""
    status, body = fetch("https://99airdrops.com/testnet-airdrops/")
    html = body.decode("utf-8", "ignore")
    out = []
    for slug in re.findall(r'href="/airdrops/([a-z0-9-]+)/"', html):
        if any(o["slug"] == slug for o in out):
            continue
        out.append({"slug": slug, "name": slug.replace("-", " ").title(),
                    "url": f"https://99airdrops.com/airdrops/{slug}/"})
    return out


def _airdropalert_testnets():
    """Daftar testnet dari https://airdropalert.com/testnet-airdrops/
    (HTML server-rendered, halaman 1-2; 12 item/halaman). Halaman 1 wajib
    berhasil; halaman 2 best-effort (gagal -> pakai hasil halaman 1)."""
    out = []
    for pno in (1, 2):
        url = ("https://airdropalert.com/testnet-airdrops/" if pno == 1
               else f"https://airdropalert.com/testnet-airdrops/page/{pno}/")
        try:
            status, body = fetch(url)
            page = body.decode("utf-8", "ignore")
        except Exception:
            if pno == 1:
                raise
            break
        for slug in re.findall(r'href="https://airdropalert\.com/airdrops/([a-z0-9-]+)/"', page):
            if any(o["slug"] == slug for o in out):
                continue
            out.append({"slug": slug, "name": slug.replace("-", " ").title(),
                        "url": f"https://airdropalert.com/airdrops/{slug}/"})
    return out


def _radar_seen(key):
    return set(state[key]["seen"])


def _radar_save(key, seen):
    with _lock:
        state[key]["seen"] = sorted(seen)[-500:]
    save_state()


def _radar_source(radar_key, source, ok, short, detail=""):
    """Lacak status satu sumber radar; alert Discord SEKALI saat transisi
    OK->ERR dan ERR->OK (status tersimpan di state['radar_errors']).
    Tidak spam bila error menetap: hanya transisi yang alert.
    Kembalikan note singkat untuk set_watcher. Dipanggil sekali per
    siklus per sumber, di jalur sukses maupun gagal."""
    key = f"{radar_key}:{source}"
    with _lock:
        errs = state.setdefault("radar_errors", {})
        prev = errs.get(key, "ok")
        errs[key] = "ok" if ok else f"ERR {short}"
    save_state()
    if ok and prev != "ok":
        alert(radar_key, f"RADAR PULIH [{source}] {radar_key}: {detail or 'ok lagi'} (sebelumnya {prev})")
    elif not ok and prev == "ok":
        hint = ""
        if source == "airdrops.io" and "403" in (detail or ""):
            hint = " (kemungkinan blokir IP datacenter oleh Cloudflare; kaki cadangan airdropalert tetap jalan)"
        alert(radar_key, f"RADAR ERROR [{source}] {radar_key}: {detail or short}{hint}")
    return f"{source} {'ok' if ok else 'ERR ' + short}"


def watch_bounty_radar():
    while True:
        try:
            alerts = []
            notes = []
            baseline = not _radar_seen("bounty_radar")
            # --- Sherlock (API JSON) ---
            try:
                seen = _radar_seen("bounty_radar")
                for it in _sherlock_contests():
                    key = f"sherlock:{it.get('id')}"
                    if key in seen:
                        continue
                    seen.add(key)
                    if not baseline:
                        pool = it.get("prize_pool")
                        pool_s = f"{pool:,} {it.get('token', '')}".strip() if isinstance(pool, (int, float)) else "?"
                        start = time.strftime("%Y-%m-%d", time.gmtime(it["starts_at"])) if it.get("starts_at") else "?"
                        alerts.append(f"BOUNTY BARU [Sherlock] {it.get('title', '?')} — {it.get('type_label', '')}, pool {pool_s}, status {it.get('status', '?')}, mulai {start} — https://audits.sherlock.xyz/contests/{it.get('id')} — fee: cek fee dulu (tidak ada info fee di data)")
                _radar_save("bounty_radar", seen)
                _radar_source("bounty_radar", "sherlock", True, "ok")
                # Tripwire: /api/contests/stats — API daftar hanya memuat
                # FINISHED, jadi perubahan hitungan per status adalah satu-
                # satunya sinyal kontes live baru.
                try:
                    _, sbody = fetch("https://audits.sherlock.xyz/api/contests/stats")
                    stats = {row["status"]: row["count"] for row in json.loads(sbody.decode("utf-8", "ignore"))}
                    with _lock:
                        prev = state["bounty_radar"].get("sherlock_stats") or {}
                        state["bounty_radar"]["sherlock_stats"] = stats
                    save_state()
                    if prev and stats != prev:
                        diffs = [f"{k} {prev.get(k, 0)}→{v}" for k, v in stats.items() if prev.get(k, 0) != v]
                        diffs += [f"{k} {prev.get(k, 0)}→0 (hilang)" for k in prev if k not in stats]
                        alerts.append(f"SHERLOCK STATS BERUBAH: {', '.join(diffs)} — ada kontes baru/berubah status (API daftar hanya memuat kontes FINISHED, detail tidak tersedia) — cek https://audits.sherlock.xyz/contests")
                    notes.append(f"sherlock ok ({len(seen)} seen, stats={stats})")
                    _radar_source("bounty_radar", "sherlock-stats", True, "ok")
                except Exception as e:
                    notes.append(_radar_source("bounty_radar", "sherlock-stats", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                    log(f"BOUNTY_RADAR sherlock stats ERR: {type(e).__name__}: {e}", flush=True)
            except Exception as e:
                notes.append(_radar_source("bounty_radar", "sherlock", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"BOUNTY_RADAR sherlock ERR: {type(e).__name__}: {e}", flush=True)
            # --- Cantina (kompetisi + bounty, JSON ter-embed) ---
            try:
                cantina_cf = None
                for label, url, fee_field, pages in (
                    ("Cantina-kompetisi", "https://cantina.xyz/opportunities/competitions", "entryFee", 1),
                    # Bounty: ?page= diabaikan server (terverifikasi 24 Nov 2026:
                    # halaman 2 mengembalikan 10 item yang sama) — halaman 1
                    # saja (10 dari 52, urut pot terbesar).
                    ("Cantina-bounty", "https://cantina.xyz/opportunities/bounties", "submissionFee", 1),
                ):
                    for pno in range(1, pages + 1):
                        try:
                            _, body = fetch(url if pno == 1 else f"{url}?page={pno}")
                            items = _extract_cantina_items(body.decode("utf-8", "ignore"))
                        except urllib.error.HTTPError as e:
                            if e.code in (403, 429):
                                cantina_cf = f"{label} CLOUDFLARE {e.code}"
                                break
                            raise
                        seen = _radar_seen("bounty_radar")
                        for it in items:
                            key = f"cantina:{it.get('id')}"
                            if key in seen:
                                continue
                            seen.add(key)
                            if baseline:
                                continue
                            if str(it.get("status", "")).lower() not in ("live", "upcoming", "open"):
                                continue
                            pot = it.get("totalRewardPot", "?")
                            cur = it.get("currencyCode", "")
                            fee = it.get(fee_field)
                            if fee not in (None, "", "0.00", "0"):
                                fee_s = f"cek fee dulu (data Cantina: {fee_field} ${fee} {cur})"
                            else:
                                fee_s = "cek fee dulu (tidak ada info fee di data)"
                            tf = it.get("timeframe") or {}
                            end = (tf.get("end") or "?")[:10]
                            alerts.append(f"BOUNTY BARU [{label}] {it.get('name', '?')} — {it.get('company', {}).get('name', '')}, pool {pot} {cur}, status {it.get('status', '?')}, {str(tf.get('start', '?'))[:10]} s.d. {end} — {it.get('url', '')} — fee: {fee_s}")
                        _radar_save("bounty_radar", seen)
                if cantina_cf:
                    notes.append(_radar_source("bounty_radar", "cantina", False, cantina_cf, f"Cantina {cantina_cf}"))
                else:
                    notes.append("cantina ok")
                    _radar_source("bounty_radar", "cantina", True, "ok")
            except Exception as e:
                notes.append(_radar_source("bounty_radar", "cantina", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"BOUNTY_RADAR cantina ERR: {type(e).__name__}: {e}", flush=True)
            # --- Code4rena (tile HTML) ---
            try:
                seen = _radar_seen("bounty_radar")
                for it in _c4_audits():
                    key = f"c4:{it['slug']}"
                    if key in seen:
                        continue
                    seen.add(key)
                    if baseline:
                        continue
                    if it["status"] not in ("Live", "Upcoming", "Judging", "In progress"):
                        continue
                    parts = it["slug"].split("-", 2)
                    name = parts[-1].replace("-", " ").title() if len(parts) == 3 and parts[0].isdigit() else it["slug"].replace("-", " ").title()
                    alerts.append(f"BOUNTY BARU [Code4rena] {name} — status {it['status']}, hadiah {it['prize'] or '?'} — {it['url']} — fee: cek fee dulu (tidak ada info fee di data)")
                _radar_save("bounty_radar", seen)
                notes.append("c4 ok")
                _radar_source("bounty_radar", "c4", True, "ok")
            except Exception as e:
                notes.append(_radar_source("bounty_radar", "c4", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"BOUNTY_RADAR c4 ERR: {type(e).__name__}: {e}", flush=True)
            for msg in alerts:
                alert("bounty_radar", msg)
            set_watcher("bounty_radar", "; ".join(notes) + (f"; {len(alerts)} alert baru" if alerts else ""))
        except Exception as e:
            set_watcher("bounty_radar", f"ERR {type(e).__name__}: {e}")
        time.sleep(RADAR_INTERVAL)


def watch_testnet_radar():
    while True:
        try:
            alerts = []
            notes = []
            baseline = not _radar_seen("testnet_radar")
            # --- airdrops.io/latest (kartu testnet) ---
            try:
                seen = _radar_seen("testnet_radar")
                for it in _airdrops_io_latest():
                    if "testnet" not in it["text"].lower():
                        continue
                    key = f"airdropsio:{it['slug']}"
                    if key in seen:
                        continue
                    seen.add(key)
                    if not baseline:
                        alerts.append(f"TESTNET BARU [airdrops.io] {it['name']} — {it['url']} — insentif: cek halaman proyek (kartu menyebut testnet)")
                _radar_save("testnet_radar", seen)
                notes.append("airdrops.io ok")
                _radar_source("testnet_radar", "airdrops.io", True, "ok")
            except Exception as e:
                notes.append(_radar_source("testnet_radar", "airdrops.io", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"TESTNET_RADAR airdrops.io ERR: {type(e).__name__}: {e}", flush=True)
            # --- 99airdrops /testnet-airdrops ---
            try:
                seen = _radar_seen("testnet_radar")
                for it in _airdrops99_testnets():
                    key = f"99airdrops:{it['slug']}"
                    if key in seen:
                        continue
                    seen.add(key)
                    if not baseline:
                        alerts.append(f"TESTNET BARU [99airdrops] {it['name']} — {it['url']} — insentif: cek halaman proyek (daftar testnet 99airdrops)")
                _radar_save("testnet_radar", seen)
                notes.append("99airdrops ok")
                _radar_source("testnet_radar", "99airdrops", True, "ok")
            except Exception as e:
                notes.append(_radar_source("testnet_radar", "99airdrops", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"TESTNET_RADAR 99airdrops ERR: {type(e).__name__}: {e}", flush=True)
            # --- airdropalert.com/testnet-airdrops (kaki cadangan v5.4.1) ---
            try:
                seen = _radar_seen("testnet_radar")
                # Baseline per-sumber: kaki baru pertama kali jalan tidak
                # alert untuk item lama (seen-set lama belum punya kunci
                # "airdropalert:" sama sekali) — hanya simpan.
                aa_baseline = not any(k.startswith("airdropalert:") for k in seen)
                for it in _airdropalert_testnets():
                    key = f"airdropalert:{it['slug']}"
                    if key in seen:
                        continue
                    seen.add(key)
                    if not baseline and not aa_baseline:
                        alerts.append(f"TESTNET BARU [airdropalert] {it['name']} — {it['url']} — insentif: cek halaman proyek (daftar testnet airdropalert)")
                _radar_save("testnet_radar", seen)
                notes.append("airdropalert ok")
                _radar_source("testnet_radar", "airdropalert", True, "ok")
            except Exception as e:
                notes.append(_radar_source("testnet_radar", "airdropalert", False, type(e).__name__, f"{type(e).__name__}: {e}"))
                log(f"TESTNET_RADAR airdropalert ERR: {type(e).__name__}: {e}", flush=True)
            for msg in alerts:
                alert("testnet_radar", msg)
            set_watcher("testnet_radar", "; ".join(notes) + (f"; {len(alerts)} alert baru" if alerts else ""))
        except Exception as e:
            set_watcher("testnet_radar", f"ERR {type(e).__name__}: {e}")
        time.sleep(RADAR_INTERVAL)


class _Backoff(Exception):
    pass


def self_update_loop():
    while True:
        time.sleep(3600)
        try:
            r = subprocess.run(["git", "pull"], timeout=120, capture_output=True, text=True)
            out = (r.stdout + r.stderr).strip()
            log(f"SELF-UPDATE pull rc={r.returncode}: {out[:200]}", flush=True)
            if r.returncode == 0 and "Already up to date" not in out:
                c = subprocess.run([sys.executable, "-m", "py_compile", "app.py"], timeout=60, capture_output=True, text=True)
                if c.returncode == 0:
                    log("SELF-UPDATE: app.py baru OK — reload", flush=True)
                    save_state()
                    os.execv(sys.executable, [sys.executable, "app.py"])
                else:
                    log(f"SELF-UPDATE: compile gagal, tidak reload: {c.stderr[:200]}", flush=True)
        except Exception as e:
            log(f"SELF-UPDATE FAIL: {type(e).__name__}: {e}", flush=True)


class StatusHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        with _lock:
            payload = json.dumps(state, indent=1).encode()
        if self.path == "/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
        else:
            payload = f"Jo-box {VERSION} alive\n".encode()
            self.send_response(200)
            self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def log_message(self, *a):
        pass


def serve_status():
    try:
        srv = ThreadingHTTPServer(("0.0.0.0", ALLOC_PORT), StatusHandler)
        log(f"STATUS server listen 0.0.0.0:{ALLOC_PORT}", flush=True)
        srv.serve_forever()
    except Exception as e:
        log(f"STATUS server FAIL: {type(e).__name__}: {e}", flush=True)


def run(cmd):
    try:
        r = subprocess.run(cmd, timeout=60, capture_output=True, text=True)
        out = (r.stdout + r.stderr).strip().replace("\n", " | ")[:300]
        print(f"BOOT {'OK' if r.returncode == 0 else 'FAIL'} {' '.join(cmd)} -> {out}", flush=True)
        return r.returncode == 0
    except Exception as e:
        print(f"BOOT FAIL {' '.join(cmd)} -> {type(e).__name__}: {e}", flush=True)
        return False


def load_private_config():
    """Clone the private config repo (if USERNAME+ACCESS_TOKEN are set) and
    read DISCORD_WEBHOOK from config/config.json. The token is NEVER printed
    or stored: the clone URL lives only in memory, stderr is discarded, and
    the remote URL is stripped right after cloning. Any failure leaves the
    watchers running without a webhook. On success, posts one boot-test
    message so the wiring is proven end-to-end immediately."""
    user = os.environ.get("USERNAME")
    token = os.environ.get("ACCESS_TOKEN")
    if not user or not token:
        print("CONFIG: no USERNAME/ACCESS_TOKEN — webhook stays off", flush=True)
        return
    repo = "tiVan0/jo-box-secrets"
    try:
        shutil.rmtree("config", ignore_errors=True)
        url = f"https://{user}:{token}@github.com/{repo}.git"
        r = subprocess.run(["git", "clone", "--depth", "1", url, "config"],
                           timeout=60, capture_output=True, text=True)
        if r.returncode != 0:
            print(f"CONFIG: clone FAIL rc={r.returncode} — webhook stays off", flush=True)
            return
        subprocess.run(["git", "-C", "config", "remote", "set-url", "origin",
                        f"https://github.com/{repo}.git"],
                       timeout=30, capture_output=True, text=True)
        with open("config/config.json") as f:
            cfg = json.load(f)
        hook = cfg.get("DISCORD_WEBHOOK", "").strip()
        if not hook.startswith("https://discord.com/api/webhooks/"):
            print("CONFIG: config.json has no valid DISCORD_WEBHOOK — webhook stays off", flush=True)
            return
        os.environ["DISCORD_WEBHOOK"] = hook
        print("CONFIG OK: webhook loaded (private repo)", flush=True)
        try:
            req = urllib.request.Request(
                hook,
                data=json.dumps({"content": f"Jo-box {VERSION} nyala — pantau Trac, FLOP, RackNerd, Delphi, dan radar aktif."}).encode(),
                headers={**UA, "Content-Type": "application/json"}, method="POST")
            with urllib.request.urlopen(req, timeout=10) as resp:
                print(f"CONFIG: webhook boot test OK {resp.status}", flush=True)
        except urllib.error.HTTPError as e:
            body = e.read()[:200].decode("utf-8", "replace")
            print(f"CONFIG: webhook boot test FAIL HTTPError {e.code} {body}", flush=True)
        except Exception as e:
            print(f"CONFIG: webhook boot test FAIL {type(e).__name__}", flush=True)
    except Exception as e:
        print(f"CONFIG FAIL: {type(e).__name__} — webhook stays off", flush=True)


print(f"=== Jo-box test {VERSION} — watchers + radar ===", flush=True)
print("python:", sys.version.split()[0], flush=True)
print("platform:", platform.platform(), flush=True)
print("hostname:", socket.gethostname(), flush=True)
print("cpu count:", os.cpu_count(), flush=True)
print("cwd:", os.getcwd(), flush=True)
print("files:", sorted(os.listdir(".")), flush=True)

git = shutil.which("git")
print("git:", git or "MISSING", flush=True)
if git and not os.path.isdir(".git"):
    print("BOOT: no .git — linking this folder to the repo...", flush=True)
    ok = (
        run(["git", "init", "-b", "main"])
        and run(["git", "remote", "add", "origin", REPO])
        and run(["git", "fetch", "origin"])
        and run(["git", "reset", "--hard", "origin/main"])
        and run(["git", "branch", "--set-upstream-to=origin/main", "main"])
        and run(["git", "status", "--short", "--branch"])
    )
    print("BOOT: CLONE OK — folder is now a git checkout" if ok else "BOOT: CLONE FAIL — see BOOT lines above", flush=True)
    print("files after boot:", sorted(os.listdir(".")), flush=True)
elif os.path.isdir(".git"):
    print("BOOT: .git already present — already a checkout", flush=True)

load_private_config()

for url in ("https://ifconfig.me/ip", "https://api.github.com/"):
    try:
        with urllib.request.urlopen(url, timeout=15) as r:
            print(f"EGRESS OK {url} -> {r.status} {r.read(120)!r}", flush=True)
    except Exception as e:
        print(f"EGRESS FAIL {url} -> {type(e).__name__}: {e}", flush=True)

threading.Thread(target=serve_status, daemon=True).start()
threading.Thread(target=self_update_loop, daemon=True).start()
threading.Thread(target=trac_probe, daemon=True).start()
threading.Thread(target=trac_udp_probe, daemon=True).start()
threading.Thread(target=install_node, daemon=True).start()
threading.Thread(target=trac_node_trial, daemon=True).start()
threading.Thread(target=trac_validator3_setup, daemon=True).start()
threading.Thread(target=watch_delphi, args=(CONFIG["delphi"],), daemon=True).start()
threading.Thread(target=watch_flop, args=(CONFIG["flop"],), daemon=True).start()
threading.Thread(target=watch_racknerd, args=(CONFIG["racknerd"],), daemon=True).start()
threading.Thread(target=watch_flop_agent, daemon=True).start()
threading.Thread(target=watch_bounty_radar, daemon=True).start()
threading.Thread(target=watch_testnet_radar, daemon=True).start()
log("WATCHERS started: delphi + flop + racknerd + flop_agent + bounty_radar + testnet_radar", flush=True)
save_state()

n = 0
while True:
    n += 1
    print(f"heartbeat {n} - Jo-box hidup {n * 30} detik [{VERSION} watchers + radar]", flush=True)
    time.sleep(30)
