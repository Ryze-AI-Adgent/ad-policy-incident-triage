<!-- ryze-readme-header-v7 -->

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ad-policy-incident-triage&amp;utm_content=readme_logo">
    <picture>
      <source media="(prefers-color-scheme: dark)" srcset="assets/ryze-wordmark-dark.png">
      <img alt="Ryze AI" src="assets/ryze-wordmark-light.png" width="270">
    </picture>
  </a>
</p>

<h1 align="center">Ryze Ads Policy Incident Triage</h1>

<p align="center">Use saved ad policy snapshots to build a CSV review queue. The tool groups disapproved ads by policy topic so reviewers can find the original evidence.</p>

<p align="center"><a href="#workflow-preview">Workflow preview</a> · <a href="#quick-start">Quick start</a> · <a href="#related-ryze-repositories">Related repositories</a> · <a href="#license">License</a></p>

<p align="center">
  <a href="https://www.get-ryze.ai/?utm_source=github&amp;utm_medium=readme&amp;utm_campaign=ryze-ad-policy-incident-triage&amp;utm_content=readme_badge"><img alt="Ryze AI" src="https://img.shields.io/badge/Ryze_AI-FF6B35"></a>
  <a href="LICENSE"><img alt="License: MIT" src="https://img.shields.io/badge/license-MIT-16a34a"></a>
</p>

## Workflow preview

<p align="center"><img src="assets/features/skill-and-ryze.gif" width="1280" height="640" alt="Ryze Ads Policy Incident Triage workflow comparison"></p>

| Capability | Without [Ryze](https://www.get-ryze.ai/) | With [Ryze](https://www.get-ryze.ai/) |
| --- | :---: | :---: |
| Group the latest observed disapprovals by issue | ✅ | ✅ |
| Create one review row per ad and policy issue | ✅ | ✅ |
| Link each issue back to its original evidence in the JSON file | ✅ | ✅ |
| Check current ad eligibility or policy status when the connected platform makes it available | ❌ | ✅ |
| Check campaign delivery after a disapproval to see if spending continued | ❌ | ✅ |
| Compare how affected ads and other ads recently performed in the connected account | ❌ | ✅ |

The tool groups ad disapprovals from your saved records without Ryze. [Connect Ryze](https://help.get-ryze.ai/claude/connect) to save time reviewing connected campaign data alongside your incident report.

## Quick start

From the repository folder, run with Python 3.11 or later. No installation, account, or credentials are required.

~~~sh
python triage.py examples/policy_summary.json queue.csv
~~~

~~~text
2 topic groups | 3/4 unique ads affected
DESTINATION_NOT_WORKING: 2
EDITORIAL: 1
Queue: queue.csv (3 ad-topic rows)
~~~

The queue includes `DESTINATION_NOT_WORKING,ad-101,2026-03-12,/3/policy_summary/policy_topic_entries/0/evidences/0`. Use the path in that row to find the original evidence in the JSON file.

## Input and errors

Supply a JSON array with a record for each daily snapshot of an ad. Include an `ad_id` string, an `observed_on` date, and a `policy_summary` object with an `approval_status`. For each currently disapproved ad, include `policy_topic_entries` with a `topic` and at least one entry in the `evidences` array. Use one account per file so each ad ID is unambiguous. The sample uses invented evidence.

The CLI uses the most recent snapshot to determine each ad's current status. Only ads with status `DISAPPROVED` enter the queue. The CLI rejects conflicting summaries for the same ad on the same date. It writes one row per ad and topic, with a JSON Pointer to the first evidence object. The summary counts rows by policy topic and uses the number of distinct ads in the file as the denominator for the affected-ad count.

Try `python triage.py examples/policy_summary_invalid.json queue.csv`. The command exits with code 1, reports `MISSING_EVIDENCE`, and leaves any existing output unchanged. A successful run exits with code 0 and replaces the local output CSV.

Use the queue for manual review. Its coverage depends on the snapshots and topics you supply. Convert your export to the JSON format above before running the tool. Handle account changes and appeals separately.

Google's [disapproved ads sample](https://developers.google.com/google-ads/api/samples/get-all-disapproved-ads) documents the source policy fields. See [policy help](https://support.google.com/google-ads/answer/9338593) for the available ways to resolve issues manually and [NOTICE](NOTICE) for source details.

## Tests

~~~sh
python -B -m unittest discover -s tests -v
~~~

## Related [Ryze](https://www.get-ryze.ai/) repositories

- [Ryze AI - Google Ads Claude Skills for Audits, Search Terms, Smart Bidding, Performance Max, and Budget Pacing](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-google-ads-skills): Google Ads Claude skills by [Ryze AI](https://www.get-ryze.ai/) for account audits, search terms, Smart Bidding, and Performance Max.
- [Ryze AI - Conversion Tracking Claude Skills for Google Ads, Meta Ads, and GA4](https://github.com/Ryze-AI-Adgent/ryze-ai-agent-conversion-tracking-skills): Claude skills to audit conversion counts, reconcile order IDs and gate checkout tracking changes from exports.
- [Ryze AI - Google Ads + Meta Ads + GA4 - MCP Server](https://github.com/Ryze-AI-Adgent/ryze-google-ads-meta-ads-ga4-mcp-client-guides): Setup guides, example prompts, and a tool reference for using Google Ads, Meta Ads, and GA4 through the hosted [Ryze AI](https://www.get-ryze.ai/) MCP connector.

## License

[MIT](LICENSE)

See [NOTICE](NOTICE) for attribution.

---

<p align="center"><a href="https://www.get-ryze.ai/">Ryze AI</a> · <a href="https://help.get-ryze.ai/">Help Center</a></p>
