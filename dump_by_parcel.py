"""
Dump the master parcel table (public.by_parcel) to
<parcel_snapshots_path>/by_parcel_<YYYYmmdd_HHMMSS>.dump (pg_dump custom format).

Meant to be run from cron, e.g. daily at 02:00:
    0 2 * * * /usr/bin/python3 /work/geoindex/by_on_the_fly/dump_by_parcel.py >> /work/geoindex/by_on_the_fly/logs/dump_by_parcel.log 2>&1
"""
import os
import subprocess
import sys
from datetime import datetime

# settings.ini is read relative to the working directory, and cron starts elsewhere.
os.chdir(os.path.dirname(os.path.abspath(__file__)))

from read_settings import load_config

MASTER_TABLE = "public.by_parcel"


def main():
    cfg = load_config()
    os.makedirs(cfg.parcel_snapshots_path, exist_ok=True)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    out_path = os.path.join(cfg.parcel_snapshots_path, f"by_parcel_{timestamp}.dump")
    tmp_path = out_path + ".part"

    env = os.environ.copy()
    env["PGPASSWORD"] = cfg.password

    cmd = [
        "pg_dump",
        "-U", cfg.user,
        "-h", cfg.host,
        "-p", str(cfg.port),
        "-d", cfg.dbname,
        "-t", MASTER_TABLE,
        "-Fc",
        "-f", tmp_path,
    ]

    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Dumping {MASTER_TABLE} ...", flush=True)
    result = subprocess.run(cmd, env=env, stderr=subprocess.PIPE)
    if result.returncode != 0:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)
        print(f"pg_dump failed:\n{result.stderr.decode(errors='replace')}", file=sys.stderr)
        sys.exit(1)

    # Rename only after success, so a failed or interrupted run never leaves a partial .dump.
    os.replace(tmp_path, out_path)
    size_mb = os.path.getsize(out_path) / (1024 * 1024)
    print(f"[{datetime.now():%Y-%m-%d %H:%M:%S}] Snapshot saved: {out_path} ({size_mb:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
