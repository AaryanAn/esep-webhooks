import json, os, urllib.request

SLACK_URL = os.environ.get("SLACK_URL")

def _post_to_slack(text: str):
    if not SLACK_URL:
        raise RuntimeError("SLACK_URL env var is not set")
    payload = json.dumps({"text": text}).encode("utf-8")
    req = urllib.request.Request(SLACK_URL, data=payload, headers={"Content-Type":"application/json"}, method="POST")
    with urllib.request.urlopen(req) as resp:
        if resp.status != 200:
            raise RuntimeError(f"Slack returned {resp.status}")

def lambda_handler(event, context):
    body = event.get("body", event) if isinstance(event, dict) else event
    if isinstance(body, str):
        try: body = json.loads(body)
        except json.JSONDecodeError: body = {"raw": body}
    issue_url = (body.get("issue") or {}).get("html_url")
    if issue_url:
        _post_to_slack(f"New GitHub Issue: {issue_url}")
        return {"statusCode": 200, "body": json.dumps({"ok": True})}
    _post_to_slack(f"Received GitHub payload without issue.html_url: {json.dumps(body)[:400]}...")
    return {"statusCode": 200, "body": json.dumps({"ok": False, "reason": "no issue.html_url"})}
