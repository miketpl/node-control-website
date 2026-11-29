#!/usr/bin/env python3
"""Call the NodeControl licence admin API.

The token comes from the environment. List, revoke, flags, and Pro key
commands call the API. They do not open the database. On the Spark the
API listens on 127.0.0.1:5000. From anywhere else set
API_BASE=https://api.nodecontrol.io.

`maintenance --local` opens the database in this process, rolls up old
telemetry, and sends one reminder for each Free licence still unverified
after 24 hours. It does not issue a licence key. `remind-unverified --local`
sends those reminders without the telemetry roll-up. There is no timer
inside the API process.
Nothing in this file runs unless you pass a subcommand.

    export ADMIN_TOKEN='…'
    python3 admin_cli.py list
    python3 admin_cli.py list --status active
    python3 admin_cli.py revoke --code NC-ABCD-2345
    python3 admin_cli.py revoke --email person@example.com
    python3 admin_cli.py stats --since 2026-10-12 --until 2026-10-19
    python3 admin_cli.py flags get
    python3 admin_cli.py flags set free_downloads_paused false
    python3 admin_cli.py pro-key issue --email person@example.com
    python3 admin_cli.py pro-key revoke --id 12
    python3 admin_cli.py pro-key list-test
    python3 admin_cli.py pro-key revoke-test --keep 12
    python3 admin_cli.py pro-key send-links --id 12
    python3 admin_cli.py reset-device --licence NC-ABCD-2345
    python3 admin_cli.py pro-resync --subscription sub_123
    python3 admin_cli.py maintenance --local
    python3 admin_cli.py remind-unverified --local
    python3 admin_cli.py notify --template upgrade-0.9.41 --audience free_downloaded --below-version 0.9.41 --include-unknown-version --dry-run
    python3 admin_cli.py notify --template upgrade-0.9.41 --audience free_downloaded --below-version 0.9.41 --include-unknown-version --confirm
    python3 admin_cli.py notify --template upgrade-0.9.41 --audience free_downloaded --licence-id 22 --dry-run
    python3 admin_cli.py notify --template upgrade-0.9.41 --audience free_downloaded --licence-id 22,25 --dry-run
    python3 admin_cli.py notify --template upgrade-0.9.41 --audience free_all --exclude-licence-id 22,25 --confirm
    python3 admin_cli.py funnel --days 14
"""

import argparse
import json
import os
import sqlite3
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

PLACEHOLDER = "change-me-in-production"


def _token():
    token = os.environ.get("ADMIN_TOKEN", "")
    if not token or token == PLACEHOLDER:
        print(
            "ADMIN_TOKEN is unset or still the placeholder. Admin API is disabled.",
            file=sys.stderr,
        )
        sys.exit(2)
    return token


def _base():
    return os.environ.get("API_BASE", "http://127.0.0.1:5000").rstrip("/")


def api(method, path, payload=None, timeout=30):
    data = None
    headers = {
        "Authorization": f"Bearer {_token()}",
        "Accept": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        _base() + path,
        data=data,
        method=method,
        headers=headers,
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return resp.status, json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        raw = exc.read().decode("utf-8", errors="replace")
        try:
            payload = json.loads(raw) if raw else {}
        except json.JSONDecodeError:
            payload = {"error": raw or exc.reason}
        return exc.code, payload


def _die(status, payload):
    message = payload.get("error") if isinstance(payload, dict) else payload
    print(f"API {status}: {message}", file=sys.stderr)
    sys.exit(1)


def cmd_list(args):
    query = []
    if args.status:
        query.append("status=" + urllib.request.quote(args.status))
    if args.search:
        query.append("search=" + urllib.request.quote(args.search))
    path = "/api/admin/licenses"
    if query:
        path += "?" + "&".join(query)
    status, payload = api("GET", path)
    if status != 200:
        _die(status, payload)
    rows = payload.get("licenses", [])
    if not rows:
        print("No licences.")
        return
    for row in rows:
        print(
            f"{row.get('id')}\t{row.get('status')}\t{row.get('email') or '-'}\t"
            f"{row.get('source') or '-'}\t{row.get('code')}\t{row.get('created_at')}"
        )
    print(f"{len(rows)} licence(s)")


def _matches(row, code, email):
    if code:
        return (row.get("code") or "").upper() == code.upper()
    if email:
        return (row.get("email") or "").lower() == email.lower()
    return False


def cmd_revoke(args):
    if bool(args.code) == bool(args.email):
        print("Pass exactly one of --code or --email.", file=sys.stderr)
        sys.exit(2)
    search = args.code or args.email
    status, payload = api("GET", "/api/admin/licenses?search=" + urllib.request.quote(search))
    if status != 200:
        _die(status, payload)
    rows = [row for row in payload.get("licenses", []) if _matches(row, args.code, args.email)]
    if not rows:
        print("No licence matched.", file=sys.stderr)
        sys.exit(1)
    pending = [row for row in rows if row.get("status") != "revoked"]
    targets = pending or rows
    for row in targets:
        code_status, body = api("DELETE", f"/api/admin/licenses/{row['id']}")
        if code_status != 200 or not body.get("success"):
            _die(code_status, body)
        print(f"Revoked {row.get('code')} ({row.get('email')}), id {row.get('id')}")


def _print_json(status, payload):
    if status < 200 or status >= 300:
        _die(status, payload)
    print(json.dumps(payload, indent=2))


def cmd_flags_get(_args):
    _print_json(*api("GET", "/api/admin/flags"))


def cmd_flags_set(args):
    if args.key in ("free_downloads_paused", "maintenance", "free_trial_enabled"):
        value = args.value.strip().lower() in ("1", "true", "on")
    else:
        value = args.value
    _print_json(*api("PUT", "/api/admin/flags", {args.key: value}))


def cmd_pro_issue(args):
    _print_json(*api("POST", "/api/admin/pro-keys", {"email": args.email}))


def cmd_pro_revoke(args):
    _print_json(*api("POST", f"/api/admin/pro-keys/{int(args.id)}/revoke"))


def cmd_pro_list_test(_args):
    """Print id, status, and created time. Never an email or a key."""
    status, payload = api("GET", "/api/admin/pro-keys/test")
    if status != 200 or not isinstance(payload, dict):
        print("Test keys could not be listed.", file=sys.stderr)
        sys.exit(1)
    rows = payload.get("keys")
    if not isinstance(rows, list):
        print("API response was not a list.", file=sys.stderr)
        sys.exit(1)
    if not rows:
        print("No test keys.")
        return
    for row in rows:
        if not isinstance(row, dict):
            print("API response was not a list.", file=sys.stderr)
            sys.exit(1)
        print(f"{row.get('id')}\t{row.get('status')}\t{row.get('created_at')}")
    print(f"{len(rows)} test key(s)")


def cmd_pro_revoke_test(args):
    """Revoke test keys. Prints ids only."""
    keep = [int(item) for item in (args.keep or [])]
    status, payload = api("POST", "/api/admin/pro-keys/test/revoke", {"keep": keep})
    if status != 200 or not isinstance(payload, dict):
        print("Test keys were not revoked.", file=sys.stderr)
        sys.exit(1)
    revoked = payload.get("revoked")
    if not isinstance(revoked, list) or any(type(item) is not int for item in revoked):
        print("API response was not ids.", file=sys.stderr)
        sys.exit(1)
    if not revoked:
        print("No test keys revoked.")
        return
    for key_id in revoked:
        print(f"revoked {key_id}")
    print(f"{len(revoked)} test key(s) revoked")


def cmd_pro_send_links(args):
    """Resend the first-install mail. Prints a count and an id, never an address."""
    status, payload = api("POST", f"/api/admin/pro-keys/{int(args.id)}/send-links")
    if status != 200 or not isinstance(payload, dict):
        print("The links were not sent.", file=sys.stderr)
        sys.exit(1)
    sent = payload.get("sent")
    key_id = payload.get("id")
    if type(sent) is not int or type(key_id) is not int or sent != 1:
        print("API response was not counts.", file=sys.stderr)
        sys.exit(1)
    print(f"sent {sent}")
    print(f"id {key_id}")


def cmd_reset_device(args):
    quoted = urllib.request.quote(args.licence, safe="")
    _print_json(*api("POST", "/api/admin/devices/" + quoted + "/reset"))


def cmd_resync(args):
    _print_json(*api("POST", "/api/admin/pro/resync", {"subscription_id": args.subscription}))


def cmd_maintenance(_args):
    """Roll up old telemetry in this process. Does not issue a licence key.

    Also sends one reminder for each Free licence that is still unverified
    after 24 hours. A licence is reminded once.
    """
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import app  # loads ~/node-control-website/.env and migrates
    import licence_v1
    print(json.dumps(licence_v1.run_maintenance()))


def cmd_remind_unverified(_args):
    """Send the one confirmation reminder. Does not issue a licence key."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import app
    print(json.dumps(app.send_unverified_reminders()))


def _licence_ids(values):
    """Comma-separated positive integers. Repeatable flags are already a list.

    A bad token is rejected without printing it.
    """
    if not values:
        return None
    chosen = []
    seen = set()
    for raw in values:
        parts = [part.strip() for part in str(raw).split(",")]
        if not any(parts):
            print("Each licence id must be a positive integer.", file=sys.stderr)
            sys.exit(2)
        for part in parts:
            if not part:
                continue
            if not part.isdigit() or int(part) < 1:
                print("Each licence id must be a positive integer.", file=sys.stderr)
                sys.exit(2)
            number = int(part)
            if number in seen:
                continue
            seen.add(number)
            chosen.append(number)
    if not chosen:
        print("Each licence id must be a positive integer.", file=sys.stderr)
        sys.exit(2)
    return chosen


def cmd_notify(args):
    """Send one notice template. Prints counts only."""
    if args.dry_run and args.confirm:
        print("Pass either --dry-run or --confirm.", file=sys.stderr)
        sys.exit(2)
    if not args.dry_run and not args.confirm:
        print("A real send needs --confirm. Use --dry-run to count only.", file=sys.stderr)
        sys.exit(2)
    include_ids = _licence_ids(args.licence_id)
    exclude_ids = _licence_ids(args.exclude_licence_id)
    payload = {
        "template": args.template,
        "audience": args.audience,
        "dry_run": bool(args.dry_run),
        "include_unknown_version": bool(args.include_unknown_version),
    }
    if args.below_version:
        payload["below_version"] = args.below_version
    if include_ids is not None:
        payload["licence_ids"] = include_ids
    if exclude_ids is not None:
        payload["exclude_licence_ids"] = exclude_ids
    status, body = api("POST", "/api/admin/notify", payload, timeout=600)
    if status != 200 or not isinstance(body, dict):
        print(f"API {status}: request failed", file=sys.stderr)
        sys.exit(1)
    keys = ["matched", "already_sent", "opted_out", "sent", "failed"]
    if include_ids is not None or exclude_ids is not None:
        keys.append("not_matched")
    for key in keys:
        value = body.get(key)
        if not isinstance(value, int) or isinstance(value, bool):
            print("API response was not counts.", file=sys.stderr)
            sys.exit(1)
        print(f"{key} {value}")


LONDON = ZoneInfo("Europe/London")


def _load_env():
    """Pick up DB_PATH from the repo .env. Does not open the database."""
    try:
        from dotenv import load_dotenv
    except ImportError:
        return
    load_dotenv(Path(__file__).resolve().parent.parent / ".env")


def open_funnel_db():
    """Read-only connection. A missing file is an error. Writes are refused."""
    _load_env()
    path = os.path.abspath(os.environ.get("DB_PATH", "licenses.db"))
    if not os.path.isfile(path):
        print(f"No licence database at {path}", file=sys.stderr)
        sys.exit(1)
    uri = Path(path).resolve().as_uri() + "?mode=ro"
    db = sqlite3.connect(uri, uri=True)
    db.row_factory = sqlite3.Row
    return db


def _funnel_ratio(numerator, denominator):
    if not denominator:
        return "-"
    return f"{(100.0 * numerator / denominator):.1f}%"


def cmd_funnel(args):
    """Print Free-section counts for the last N UK days. Does not write."""
    days = args.days
    if days < 1:
        print("--days must be a positive integer.", file=sys.stderr)
        sys.exit(2)
    today = datetime.now(LONDON).date()
    window = [
        (today - timedelta(days=offset)).isoformat()
        for offset in range(days - 1, -1, -1)
    ]
    db = open_funnel_db()
    try:
        present = db.execute(
            "SELECT name FROM sqlite_master WHERE type = 'table' AND name = 'funnel_daily'"
        ).fetchone()
        if not present:
            print("funnel_daily is not in this database.", file=sys.stderr)
            sys.exit(1)
        trial_only = getattr(args, "trial", False)
        by_campaign = getattr(args, "by_campaign", False)
        if by_campaign and trial_only:
            rows = db.execute(
                """
                SELECT day, utm_source, utm_campaign, utm_content, event, count
                FROM funnel_daily
                WHERE day >= ? AND day <= ? AND event LIKE 'trial_%'
                ORDER BY day, utm_source, utm_campaign, utm_content, event
                """,
                (window[0], window[-1]),
            ).fetchall()
        elif by_campaign:
            rows = db.execute(
                """
                SELECT day, utm_source, utm_campaign, utm_content, event, count
                FROM funnel_daily
                WHERE day >= ? AND day <= ?
                ORDER BY day, utm_source, utm_campaign, utm_content, event
                """,
                (window[0], window[-1]),
            ).fetchall()
        elif trial_only:
            rows = db.execute(
                """
                SELECT day, event, count FROM funnel_daily
                WHERE day >= ? AND day <= ? AND event LIKE 'trial_%'
                ORDER BY day, event
                """,
                (window[0], window[-1]),
            ).fetchall()
        else:
            rows = db.execute(
                "SELECT day, event, count FROM funnel_daily WHERE day >= ? AND day <= ?",
                (window[0], window[-1]),
            ).fetchall()
    finally:
        db.close()
    if by_campaign:
        print("day\tutm_source\tutm_campaign\tutm_content\tevent\tcount")
        for row in rows:
            print(
                f"{row['day']}\t{row['utm_source']}\t{row['utm_campaign']}\t"
                f"{row['utm_content']}\t{row['event']}\t{int(row['count'])}"
            )
        return
    if trial_only:
        totals = {}
        for row in rows:
            key = (row["day"], row["event"])
            totals[key] = totals.get(key, 0) + int(row["count"])
        print("day\tevent\tcount")
        for day, event in sorted(totals):
            print(f"{day}\t{event}\t{totals[(day, event)]}")
        return
    counts = {}
    for row in rows:
        key = (row["day"], row["event"])
        counts[key] = counts.get(key, 0) + int(row["count"])
    print(
        "day\tfree_section_view\tfree_form_start\tfree_form_submit\t"
        "form_start/section_view\tsubmit/form_start\t"
        "app_first_launch\tapp_first_device_added\tapp_first_task_run"
    )
    for day in window:
        view = counts.get((day, "free_section_view"), 0)
        start = counts.get((day, "free_form_start"), 0)
        submit = counts.get((day, "free_form_submit"), 0)
        first_launch = counts.get((day, "app_first_launch"), 0)
        first_device = counts.get((day, "app_first_device_added"), 0)
        first_task = counts.get((day, "app_first_task_run"), 0)
        print(
            f"{day}\t{view}\t{start}\t{submit}\t"
            f"{_funnel_ratio(start, view)}\t{_funnel_ratio(submit, start)}\t"
            f"{first_launch}\t{first_device}\t{first_task}"
        )


def cmd_subscribers(_args):
    """Print update opt-in counts. No addresses."""
    db = open_funnel_db()
    try:
        present = db.execute(
            "SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'update_subscribers'"
        ).fetchone()
        if not present:
            print("submitted 0")
            print("confirmed 0")
            print("unsubscribed 0")
            return
        row = db.execute(
            """
            SELECT
                COUNT(*) AS submitted,
                SUM(CASE WHEN confirmed_at != '' AND unsubscribed_at = '' THEN 1 ELSE 0 END) AS confirmed,
                SUM(CASE WHEN unsubscribed_at != '' THEN 1 ELSE 0 END) AS unsubscribed
            FROM update_subscribers
            """
        ).fetchone()
    finally:
        db.close()
    print(f"submitted {int(row['submitted'] or 0)}")
    print(f"confirmed {int(row['confirmed'] or 0)}")
    print(f"unsubscribed {int(row['unsubscribed'] or 0)}")


def cmd_lease_keygen(args):
    """Write a lease seed into the env file. Prints the public key and key id only."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import trial
    code = trial.keygen(args.env_file, next_key=args.next, overwrite=args.overwrite)
    if code:
        sys.exit(code)


def cmd_lease_rotate(args):
    """Move the next lease key into the current slot. Does not print the seed."""
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import trial
    code = trial.rotate(args.env_file)
    if code:
        sys.exit(code)


def cmd_trial_reset(args):
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import trial
    has_id = args.id is not None
    has_email = bool(args.email)
    if has_id == has_email:
        print("Pass --id or --email, not both.", file=sys.stderr)
        sys.exit(2)
    if has_email:
        code = trial.reset_by_email(args.email, bool(args.confirm))
    else:
        code = trial.reset_trial(args.id, bool(args.confirm))
    if code:
        sys.exit(code)


def cmd_trial_reminders(args):
    if args.dry_run and args.confirm:
        print("Pass either --dry-run or --confirm.", file=sys.stderr)
        sys.exit(2)
    here = os.path.dirname(os.path.abspath(__file__))
    if here not in sys.path:
        sys.path.insert(0, here)
    import trial
    trial.run_reminders(bool(args.confirm) and not args.dry_run)


def cmd_stats(args):
    query = []
    if args.since:
        query.append("since=" + urllib.request.quote(args.since))
    if args.until:
        query.append("until=" + urllib.request.quote(args.until))
    path = "/api/admin/stats" + ("?" + "&".join(query) if query else "")
    status, payload = api("GET", path)
    if status != 200:
        _die(status, payload)
    print(
        f"All time: {payload.get('total_licenses')} licences, "
        f"{payload.get('active')} active, {payload.get('unverified')} unverified, "
        f"{payload.get('pending')} pending, "
        f"{payload.get('total_downloads')} redeems"
    )
    window = payload.get("window", {})
    print(f"Window {window.get('since')} to {window.get('until')} (UTC)")
    print("source\tmedium\trequested\tverified\tunverified\tredeemed")
    for row in payload.get("by_source", []):
        print(
            f"{row['source']}\t{row['medium']}\t{row['requested']}\t"
            f"{row['verified']}\t{row.get('unverified', 0)}\t{row['redeemed']}"
        )
    print("source\tutm_campaign\tutm_content\trequested\tverified\tredeemed")
    for row in payload.get("by_campaign", []):
        print(
            f"{row['source']}\t{row['utm_campaign']}\t{row['utm_content']}\t"
            f"{row['requested']}\t{row['verified']}\t{row['redeemed']}"
        )
    print("platform\tkind\tutm_source\tutm_campaign\tutm_content\tevents\tlicences")
    for row in payload.get("download_events", []):
        print(
            f"{row['platform']}\t{row['kind']}\t{row.get('utm_source', 'none')}\t"
            f"{row.get('utm_campaign', 'none')}\t{row.get('utm_content', 'none')}\t"
            f"{row['events']}\t{row['licences']}"
        )


def main(argv=None):
    parser = argparse.ArgumentParser(description="NodeControl licence admin CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    list_cmd = sub.add_parser("list", help="List licences")
    list_cmd.add_argument("--status", help="pending, active, or revoked")
    list_cmd.add_argument("--search", help="email, name, company, or code")
    list_cmd.set_defaults(func=cmd_list)

    revoke_cmd = sub.add_parser("revoke", help="Revoke by code or email")
    revoke_cmd.add_argument("--code", help="NC-XXXX-XXXX")
    revoke_cmd.add_argument("--email", help="exact email address")
    revoke_cmd.set_defaults(func=cmd_revoke)

    lease_keygen = sub.add_parser(
        "lease-keygen",
        help="Write a lease signing seed into the env file and print the public key",
    )
    lease_keygen.add_argument(
        "--env-file",
        default=None,
        help="Env file to update. Default is the server .env next to this backend",
    )
    lease_keygen.add_argument(
        "--next",
        action="store_true",
        help="Write LEASE_SIGNING_KEY_NEXT and LEASE_SIGNING_KID_NEXT",
    )
    lease_keygen.add_argument(
        "--overwrite",
        action="store_true",
        help="Replace a signing seed that is already set",
    )
    lease_keygen.set_defaults(func=cmd_lease_keygen)

    lease_rotate = sub.add_parser(
        "lease-rotate",
        help="Move the next lease signing key into the current slot",
    )
    lease_rotate.add_argument(
        "--env-file",
        default=None,
        help="Env file to update. Default is the server .env next to this backend",
    )
    lease_rotate.set_defaults(func=cmd_lease_rotate)

    trial_reset = sub.add_parser("trial-reset", help="Delete one trial row. Dry run unless --confirm")
    trial_reset.add_argument("--id", type=int)
    trial_reset.add_argument("--email", help="Find the trial by email. The address is not printed")
    trial_reset.add_argument("--confirm", action="store_true")
    trial_reset.set_defaults(func=cmd_trial_reset)

    trial_reminders = sub.add_parser(
        "trial-reminders",
        help="Send day-11 and day-14 trial reminders. Dry run unless --confirm",
    )
    trial_reminders.add_argument("--dry-run", action="store_true")
    trial_reminders.add_argument("--confirm", action="store_true")
    trial_reminders.set_defaults(func=cmd_trial_reminders)

    funnel_cmd = sub.add_parser("funnel", help="Free-section daily counts. Read-only")
    funnel_cmd.add_argument("--days", type=int, required=True, help="UK days to print, including today")
    funnel_cmd.add_argument(
        "--trial",
        action="store_true",
        help="Trial events only, one count per UK day",
    )
    funnel_cmd.add_argument(
        "--by-campaign",
        action="store_true",
        help="One row per UK day, source, campaign, content and event",
    )
    funnel_cmd.set_defaults(func=cmd_funnel)

    subscribers = sub.add_parser("subscribers", help="Update opt-in counts. Read-only")
    subscribers.set_defaults(func=cmd_subscribers)

    stats_cmd = sub.add_parser("stats", help="Registrations by source, and download events")
    stats_cmd.add_argument("--since", help="UTC date, inclusive, e.g. 2026-10-12")
    stats_cmd.add_argument("--until", help="UTC date, exclusive, e.g. 2026-10-19")
    stats_cmd.set_defaults(func=cmd_stats)

    flags = sub.add_parser("flags", help="Read or set the kill-switch flags")
    flags_sub = flags.add_subparsers(dest="flags_command", required=True)
    flags_get = flags_sub.add_parser("get", help="Show the current flags")
    flags_get.set_defaults(func=cmd_flags_get)
    flags_set = flags_sub.add_parser("set", help="Set one flag. Takes effect within 10 seconds")
    flags_set.add_argument("key")
    flags_set.add_argument("value")
    flags_set.set_defaults(func=cmd_flags_set)

    pro_key = sub.add_parser("pro-key", help="Issue, revoke, or resend links for a manual Professional key")
    pro_sub = pro_key.add_subparsers(dest="pro_command", required=True)
    issue = pro_sub.add_parser("issue", help="Create a key for a hand-added beta address")
    issue.add_argument("--email", required=True)
    issue.set_defaults(func=cmd_pro_issue)
    pro_revoke = pro_sub.add_parser("revoke", help="Revoke one Professional key by id")
    pro_revoke.add_argument("--id", required=True, type=int)
    pro_revoke.set_defaults(func=cmd_pro_revoke)
    list_test = pro_sub.add_parser("list-test", help="List Stripe test-mode keys. No emails")
    list_test.set_defaults(func=cmd_pro_list_test)
    revoke_test = pro_sub.add_parser("revoke-test", help="Revoke Stripe test-mode keys")
    revoke_test.add_argument(
        "--keep",
        action="append",
        default=[],
        type=int,
        help="Leave this test key id active. Repeat for more than one",
    )
    revoke_test.set_defaults(func=cmd_pro_revoke_test)
    send_links = pro_sub.add_parser("send-links", help="Email the first-install links again")
    send_links.add_argument("--id", required=True, type=int)
    send_links.set_defaults(func=cmd_pro_send_links)

    reset = sub.add_parser("reset-device", help="Clear the active device and the move counter")
    reset.add_argument("--licence", required=True, help="NC- or NCP- key")
    reset.set_defaults(func=cmd_reset_device)

    resync = sub.add_parser("pro-resync", help="Re-read one Stripe subscription")
    resync.add_argument("--subscription", required=True)
    resync.set_defaults(func=cmd_resync)

    maintenance = sub.add_parser(
        "maintenance",
        help="Roll up telemetry older than the retention window. Does not issue keys",
    )
    maintenance.add_argument(
        "--local",
        action="store_true",
        required=True,
        help="Open the database in this process",
    )
    maintenance.set_defaults(func=cmd_maintenance)

    remind = sub.add_parser(
        "remind-unverified",
        help="Email one confirmation reminder for Free licences still unverified after 24 hours",
    )
    remind.add_argument(
        "--local",
        action="store_true",
        required=True,
        help="Open the database in this process",
    )
    remind.set_defaults(func=cmd_remind_unverified)

    notify = sub.add_parser("notify", help="Send a service notice. Prints counts only")
    notify.add_argument("--template", required=True)
    notify.add_argument(
        "--audience",
        required=True,
        choices=("free_downloaded", "free_all", "pro_active", "all", "update_subscribers"),
    )
    notify.add_argument("--below-version", default="", help="Only licences whose newest known version is below this")
    notify.add_argument(
        "--include-unknown-version",
        action="store_true",
        help="With --below-version, also include licences with no known version",
    )
    notify.add_argument("--dry-run", action="store_true", help="Count only. Nothing is sent")
    notify.add_argument("--confirm", action="store_true", help="Send. Required for a real run")
    notify.add_argument(
        "--licence-id",
        action="append",
        default=[],
        metavar="IDS",
        help="Only these ids, comma-separated. Repeat to add more",
    )
    notify.add_argument(
        "--exclude-licence-id",
        action="append",
        default=[],
        metavar="IDS",
        help="Leave these ids out. Same form as --licence-id",
    )
    notify.set_defaults(func=cmd_notify)

    args = parser.parse_args(argv)
    args.func(args)


if __name__ == "__main__":
    main()
