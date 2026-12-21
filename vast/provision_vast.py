#!/usr/bin/env python3
"""Provision a temporary Vast.ai GPU for Vast Gödel (stdlib only).

The Vast API key is read from an environment variable (default VAST_API_KEY, or --key-env
VAST_API_KEY_DREW). It is never printed and never written to disk or to the instance.

Safety conventions (as in Drew's Hypatia kit):
  * Read-only by default: `offers` and `status` never change anything.
  * `up` requires --yes to rent. Instances are labelled with LABEL_PREFIX so that
    `down` refuses to destroy anything that is not a vast-godel instance
    (Drew's Hypatia instances are never touched).

  python3 vast/provision_vast.py offers --min-vram 32
  python3 vast/provision_vast.py up --yes --min-vram 32 --max-dph 0.8 --disk 160
  python3 vast/provision_vast.py status
  python3 vast/provision_vast.py ssh -- '<command>'
  python3 vast/provision_vast.py tunnel --local-port 18081 --remote-port 8081   # model API
  python3 vast/provision_vast.py down --yes
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

VAST_API = "https://console.vast.ai/api/v0"
VAST_API_V1 = "https://console.vast.ai/api/v1"
LABEL_PREFIX = "vast-godel"
STATE = Path(os.environ.get("VAST_GODEL_STATE", str(Path(__file__).resolve().parent / ".vast_godel_state.json")))
DEFAULT_IMAGE = "pytorch/pytorch:2.8.0-cuda12.8-cudnn9-runtime"


class VastError(RuntimeError):
    pass


def api_key(key_env: str) -> str:
    k = os.environ.get(key_env) or ""
    if not k:
        raise VastError(f"environment variable {key_env} is not set")
    return k


def ssh_key_for(key_env: str) -> str:
    return os.path.expanduser("~/.ssh/vast_drew_ed25519" if key_env == "VAST_API_KEY_DREW" else "~/.ssh/vast_ed25519")


def req(path: str, method: str = "GET", body=None, key_env: str = "VAST_API_KEY", v1: bool = False):
    url = (VAST_API_V1 if v1 else VAST_API) + path
    data = json.dumps(body).encode() if body is not None else None
    r = urllib.request.Request(url, data=data, method=method)
    r.add_header("Authorization", "Bearer " + api_key(key_env))
    r.add_header("Content-Type", "application/json")
    try:
        with urllib.request.urlopen(r, timeout=60) as resp:
            txt = resp.read().decode()
            return json.loads(txt) if txt else {}
    except urllib.error.HTTPError as e:
        err = VastError(f"{method} {path} -> HTTP {e.code}: {e.read().decode('utf-8', 'replace')[:300]}")
        err.code = e.code  # type: ignore[attr-defined]
        raise err


def list_instances(key_env):
    try:
        d = req("/instances/", key_env=key_env, v1=True)
    except VastError:
        d = req("/instances/", key_env=key_env)
    return d.get("instances", d if isinstance(d, list) else [])


def get_instance(iid, key_env):
    for i in list_instances(key_env):
        if str(i.get("id")) == str(iid):
            return i
    return None


def search_offers(min_vram_gb, max_dph=None, min_reliability=0.98, min_disk_gb=120, min_inet_down=300,
                  min_cuda=12.6, key_env="VAST_API_KEY", limit=100, gpu_names=None):
    q = {"num_gpus": {"eq": 1}, "rentable": {"eq": True}, "rented": {"eq": False},
         "gpu_ram": {"gte": int(min_vram_gb * 1000)}, "reliability2": {"gte": min_reliability},
         "disk_space": {"gte": min_disk_gb}, "inet_down": {"gte": min_inet_down},
         "cuda_max_good": {"gte": min_cuda}, "direct_port_count": {"gte": 1},
         "order": [["dph_total", "asc"]], "type": "on-demand", "limit": limit}
    if max_dph:
        q["dph_total"] = {"lte": float(max_dph)}
    offers = req("/bundles/", method="POST", body=q, key_env=key_env).get("offers") or []
    out = []
    for o in offers:
        if float(o.get("gpu_ram") or 0) < min_vram_gb * 1000 * 0.95:
            continue
        if o.get("verification") == "deverified":
            continue
        if gpu_names and o.get("gpu_name") not in gpu_names:
            continue
        out.append(o)
    return out


def offer_row(o):
    return {"offer_id": o.get("id"), "gpu": o.get("gpu_name"), "vram_gb": round(float(o.get("gpu_ram") or 0) / 1024, 1),
            "dph": round(float(o.get("dph_total") or 0), 3), "reliability": round(float(o.get("reliability2") or 0), 4),
            "down_mbps": round(float(o.get("inet_down") or 0)), "disk_gb": round(float(o.get("disk_space") or 0)),
            "cuda": o.get("cuda_max_good"), "location": o.get("geolocation")}


def load_state():
    return json.loads(STATE.read_text()) if STATE.exists() else {}


def save_state(s):
    STATE.write_text(json.dumps(s, indent=2) + "\n")


def ssh_target(inst):
    # prefer direct ssh
    ports = inst.get("ports") or {}
    direct = ports.get("22/tcp")
    if inst.get("public_ipaddr") and direct:
        return inst["public_ipaddr"].strip(), int(direct[0]["HostPort"])
    return inst.get("ssh_host"), int(inst.get("ssh_port") or 22)


def ssh_cmd(key_env, inst):
    host, port = ssh_target(inst)
    return ["ssh", "-i", ssh_key_for(key_env), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
            "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=30", "-o", "LogLevel=ERROR",
            "-p", str(port), f"root@{host}"]


def cmd_offers(a):
    offers = search_offers(a.min_vram, a.max_dph, key_env=a.key_env, min_disk_gb=a.disk)
    print(json.dumps([offer_row(o) for o in offers[: a.limit]], indent=2))
    print(f"{len(offers)} offers with >= {a.min_vram} GB VRAM")


def cmd_up(a):
    offers = search_offers(a.min_vram, a.max_dph, key_env=a.key_env, min_disk_gb=a.disk)
    if not offers:
        sys.exit("no matching offers")
    pick = offers[0] if not a.offer else next((o for o in offers if str(o["id"]) == str(a.offer)), None)
    if pick is None:
        sys.exit("offer not found")
    env = {"-p %d:%d" % (a.ui_port, a.ui_port): "1"}
    onstart = "bash -c 'mkdir -p /workspace; nohup bash /workspace/vast-godel-src/vast/onstart.sh >/dev/null 2>&1 &'"
    plan = {"offer": offer_row(pick), "image": a.image, "disk_gb": a.disk, "label": a.label,
            "note": "upload the repo with `sync` after boot, then run vast/onstart.sh over ssh"}
    print(json.dumps(plan, indent=2))
    if not a.yes:
        print("dry run: pass --yes to rent")
        return
    body = {"client_id": "me", "image": a.image, "disk": a.disk, "runtype": "ssh_direct", "label": a.label,
            "cancel_unavail": True, "env": env}
    res = req(f"/asks/{pick['id']}/", method="PUT", body=body, key_env=a.key_env)
    if not res.get("success") or not res.get("new_contract"):
        sys.exit(f"rent failed: {str(res)[:300]}")
    iid = int(res["new_contract"])
    save_state({"instance_id": iid, "label": a.label, "key_env": a.key_env, "offer": offer_row(pick),
                "rented_at": time.time(), "rented_at_local": time.strftime("%Y-%m-%d %H:%M:%S %Z")})
    print(f"rented instance {iid}")
    t0 = time.time()
    while time.time() - t0 < a.wait:
        inst = get_instance(iid, a.key_env)
        if inst and inst.get("actual_status") == "running":
            host, port = ssh_target(inst)
            p = subprocess.run(ssh_cmd(a.key_env, inst) + ["echo READY"], capture_output=True, text=True, timeout=30)
            if "READY" in p.stdout:
                print(f"running; ssh -p {port} root@{host}")
                return
        time.sleep(8)
    print("instance not reachable over ssh yet; check `status`")


def cmd_status(a):
    st = load_state()
    rows = []
    for i in list_instances(a.key_env):
        rows.append({"id": i.get("id"), "label": i.get("label"), "status": i.get("actual_status"),
                     "gpu": i.get("gpu_name"), "dph": i.get("dph_total"),
                     "ours": (i.get("label") or "").startswith(LABEL_PREFIX)})
    print(json.dumps({"state": st, "instances": rows}, indent=2))


def _our_instance(a):
    st = load_state()
    iid = a.instance or st.get("instance_id")
    if not iid:
        sys.exit("no instance in state; pass --instance")
    inst = get_instance(iid, a.key_env)
    if not inst:
        sys.exit(f"instance {iid} not found")
    return iid, inst


def cmd_ssh(a):
    iid, inst = _our_instance(a)
    cmd = " ".join(a.cmd) if a.cmd else "echo READY"
    p = subprocess.run(ssh_cmd(a.key_env, inst) + [cmd], text=True)
    sys.exit(p.returncode)


def cmd_sync(a):
    iid, inst = _our_instance(a)
    host, port = ssh_target(inst)
    root = Path(__file__).resolve().parent.parent
    ssh = " ".join(ssh_cmd(a.key_env, inst)[:-1])
    subprocess.run(ssh_cmd(a.key_env, inst) + ["mkdir -p /workspace/vast-godel-src"], check=True)
    cmd = ["rsync", "-az", "--delete", "-e", ssh, "--exclude", ".git", "--exclude", ".venv", "--exclude", "__pycache__",
           "--exclude", ".vast_godel_state.json", f"{root}/", f"root@{host}:/workspace/vast-godel-src/"]
    subprocess.run(cmd, check=True)
    print("synced repo to /workspace/vast-godel-src")


def cmd_tunnel(a):
    iid, inst = _our_instance(a)
    host, port = ssh_target(inst)
    cmd = ["ssh", "-i", ssh_key_for(a.key_env), "-o", "StrictHostKeyChecking=no", "-o", "UserKnownHostsFile=/dev/null",
           "-o", "BatchMode=yes", "-o", "LogLevel=ERROR", "-o", "ServerAliveInterval=30", "-o", "ExitOnForwardFailure=yes",
           "-N", "-L", f"127.0.0.1:{a.local_port}:127.0.0.1:{a.remote_port}", "-p", str(port), f"root@{host}"]
    p = subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    st = load_state()
    st.setdefault("tunnels", []).append({"pid": p.pid, "local_port": a.local_port, "remote_port": a.remote_port})
    save_state(st)
    print(f"tunnel pid {p.pid}: 127.0.0.1:{a.local_port} -> instance 127.0.0.1:{a.remote_port}")


def cmd_down(a):
    st = load_state()
    iid = a.instance or st.get("instance_id")
    if not iid:
        print("nothing to destroy")
        return
    inst = get_instance(iid, a.key_env)
    if inst is None:
        print(f"instance {iid} already gone")
        STATE.unlink(missing_ok=True)
        return
    label = inst.get("label") or ""
    if not label.startswith(LABEL_PREFIX):
        sys.exit(f"refusing to destroy instance {iid}: label {label!r} is not a {LABEL_PREFIX}* instance")
    if not a.yes:
        print(f"dry run: would destroy {iid} ({label}); pass --yes")
        return
    for t in st.get("tunnels", []):
        try:
            os.kill(int(t["pid"]), 15)
        except Exception:
            pass
    for _ in range(3):
        try:
            req(f"/instances/{iid}/", method="DELETE", key_env=a.key_env)
        except VastError as e:
            if getattr(e, "code", None) == 404:
                break
        time.sleep(3)
        if get_instance(iid, a.key_env) is None:
            break
    gone = get_instance(iid, a.key_env) is None
    print(f"instance {iid} destroyed" if gone else f"instance {iid} STILL PRESENT - check the Vast console")
    if gone:
        STATE.unlink(missing_ok=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--key-env", default="VAST_API_KEY")
    sub = ap.add_subparsers(dest="cmd", required=True)
    o = sub.add_parser("offers"); o.add_argument("--min-vram", type=float, default=32); o.add_argument("--max-dph", type=float)
    o.add_argument("--disk", type=int, default=120); o.add_argument("--limit", type=int, default=10)
    u = sub.add_parser("up"); u.add_argument("--yes", action="store_true"); u.add_argument("--min-vram", type=float, default=32)
    u.add_argument("--max-dph", type=float); u.add_argument("--disk", type=int, default=160); u.add_argument("--offer")
    u.add_argument("--image", default=DEFAULT_IMAGE); u.add_argument("--label", default=LABEL_PREFIX + "-tmp")
    u.add_argument("--ui-port", type=int, default=8080); u.add_argument("--wait", type=int, default=900)
    sub.add_parser("status")
    s = sub.add_parser("ssh"); s.add_argument("--instance"); s.add_argument("cmd", nargs=argparse.REMAINDER)
    y = sub.add_parser("sync"); y.add_argument("--instance")
    t = sub.add_parser("tunnel"); t.add_argument("--instance"); t.add_argument("--local-port", type=int, default=18081)
    t.add_argument("--remote-port", type=int, default=8081)
    d = sub.add_parser("down"); d.add_argument("--yes", action="store_true"); d.add_argument("--instance")
    a = ap.parse_args()
    if getattr(a, "cmd", None) == "ssh" and a.cmd and a.cmd[0] == "--":
        a.cmd = a.cmd[1:]
    {"offers": cmd_offers, "up": cmd_up, "status": cmd_status, "ssh": cmd_ssh, "sync": cmd_sync,
     "tunnel": cmd_tunnel, "down": cmd_down}[a.cmd](a)


if __name__ == "__main__":
    main()
