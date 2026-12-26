"""Find reels the owner sent back with "Another" and start a factory run to remake each one.
Run by the agent every 15 min. Prints nothing secret; uses the gh CLI that GitHub Actions provides."""
import subprocess
from datetime import datetime, timezone, timedelta
from common import Supabase, log

RETRY_AFTER = timedelta(hours=3)   # a remake normally takes under an hour; if nothing came back, try again


def main():
    db = Supabase()
    posts = db.select("posts", "select=id,hook&status=eq.regenerating&order=id")
    sent = db.settings().get("regen_sent") or {}
    now = datetime.now(timezone.utc)
    for p in posts:
        last = sent.get(str(p["id"]))
        if last and now - datetime.fromisoformat(last) < RETRY_AFTER:
            continue
        r = subprocess.run(["gh", "workflow", "run", "factory.yml", "-f", "mode=regen", "-f", f"post_id={p['id']}"],
                           capture_output=True, text=True)
        log(f"remake {p['id']} ({p.get('hook')}):", "started" if r.returncode == 0 else r.stderr.strip()[:200])
        if r.returncode == 0:
            sent[str(p["id"])] = now.isoformat()
    live = {str(p["id"]) for p in posts}
    sent = {k: v for k, v in sent.items() if k in live}
    db.upsert("settings", [{"key": "regen_sent", "value": sent}], "key")


if __name__ == "__main__":
    main()
