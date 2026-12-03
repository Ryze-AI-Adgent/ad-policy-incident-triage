"""Build a manual review queue from local ad policy snapshots."""

import argparse
from collections import Counter
import csv
from datetime import date
import json
from pathlib import Path
import re
import sys


def latest_records(records):
    if not isinstance(records, list):
        raise ValueError("INVALID_INPUT expected a JSON array")
    latest = {}
    snapshots = {}
    for index, record in enumerate(records):
        if not isinstance(record, dict):
            raise ValueError(f"INVALID_RECORD /{index}")
        ad_id, observed_on = record.get("ad_id"), record.get("observed_on")
        summary = record.get("policy_summary")
        if not isinstance(ad_id, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", ad_id):
            raise ValueError(f"INVALID_AD_ID /{index}/ad_id")
        if not isinstance(observed_on, str) or not re.fullmatch(r"\d{4}-\d{2}-\d{2}", observed_on):
            raise ValueError(f"INVALID_DATE /{index}/observed_on")
        try:
            observed = date.fromisoformat(observed_on)
        except ValueError as error:
            raise ValueError(f"INVALID_DATE /{index}/observed_on") from error
        approval = summary.get("approval_status") if isinstance(summary, dict) else None
        if not isinstance(approval, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]*", approval):
            raise ValueError(f"INVALID_STATUS /{index}/policy_summary/approval_status")
        previous_summary = snapshots.setdefault((ad_id, observed), summary)
        if previous_summary != summary:
            raise ValueError(f"CONFLICTING_SNAPSHOT /{index} ad_id={ad_id} date={observed}")
        if ad_id not in latest or observed > latest[ad_id][0]:
            latest[ad_id] = (observed, index, summary)
    return latest


def evidence_by_topic(index, summary):
    entries_path = f"/{index}/policy_summary/policy_topic_entries"
    entries = summary.get("policy_topic_entries")
    if not isinstance(entries, list) or not entries:
        raise ValueError(f"MISSING_TOPICS {entries_path}")

    pointers = {}
    for entry_index, entry in enumerate(entries):
        entry_path = f"{entries_path}/{entry_index}"
        topic = entry.get("topic") if isinstance(entry, dict) else None
        if not isinstance(topic, str) or not re.fullmatch(r"[A-Z][A-Z0-9_]*", topic):
            raise ValueError(f"INVALID_TOPIC {entry_path}/topic")
        evidence = entry.get("evidences")
        if not isinstance(evidence, list) or not evidence or not isinstance(evidence[0], dict) or not evidence[0]:
            raise ValueError(f"MISSING_EVIDENCE {entry_path}/evidences")
        pointers.setdefault(topic, f"{entry_path}/evidences/0")
    return pointers


def triage(source, output):
    if source.resolve() == output.resolve():
        raise ValueError("OUTPUT_CONFLICT queue path is the input file")
    with source.open(encoding="utf-8-sig") as stream:
        latest = latest_records(json.load(stream))

    queue = []
    affected = set()
    for ad_id, (observed, index, summary) in latest.items():
        if summary["approval_status"] != "DISAPPROVED":
            continue
        affected.add(ad_id)
        for topic, pointer in evidence_by_topic(index, summary).items():
            queue.append((topic, ad_id, observed.isoformat(), pointer))

    with output.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(("topic", "ad_id", "observed_on", "evidence_pointer"))
        writer.writerows(sorted(queue))

    counts = Counter(row[0] for row in queue)
    print(f"{len(counts)} topic groups | {len(affected)}/{len(latest)} unique ads affected")
    for topic, count in sorted(counts.items()):
        print(f"{topic}: {count}")
    print(f"Queue: {output} ({len(queue)} ad-topic rows)")
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", action="version", version="1.0.0")
    parser.add_argument("source", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    try:
        return triage(args.source, args.output)
    except (OSError, ValueError) as error:
        print(f"INPUT_ERROR {error}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
