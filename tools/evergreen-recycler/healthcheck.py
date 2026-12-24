#!/usr/bin/env python3
"""Check the running worker without publishing, claiming slots or logging credentials."""
import argparse
from datetime import timedelta
import json
import os
from pathlib import Path
import sys
import time
from urllib.error import URLError
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from app import load_env, now_utc, slot_start

ROOT = Path(__file__).resolve().parent


def assess(state, connection, moment):
    settings = state['settings']
    issues = []
    if not state['live']:
        return 'Dry run', issues
    if settings['paused']:
        return 'Paused', issues
    history = state['history']
    if any(row['status'] in ('uncertain', 'sending') for row in history):
        issues.append('Unresolved attempt. Check Micro.blog Posts and posting history.')
    if not state['next']['article']:
        issues.append('No eligible article right now. Review the queue.')
    today = moment.astimezone(ZoneInfo(settings['timezone'])).date()
    for offset in range(15):
        day = today - timedelta(days=offset)
        start = slot_start(settings, day, fold=1)  # Allow both fall-back windows.
        if start is None:
            continue
        status = next((r['status'] for r in history if r['slot'] == day.isoformat()), None)
        if status == 'accepted':
            break
        if status == 'rejected' or moment >= start + timedelta(minutes=settings['grace_minutes']):
            issues.append('%s slot %s. Check posting history.' % (day, status or 'missed'))
            break
    destination = settings['destination']
    try:
        if not destination or not any(d['uid'] == destination for d in connection(destination)['destinations']):
            issues.append('Micro.blog destination missing. Check the destination UID.')
    except (OSError, ValueError, KeyError, TypeError):
        issues.append('Micro.blog configuration failed. Check token, network and service.')
    return 'Live publishing checks passed' if not issues else 'Needs attention', issues


def check():
    load_env(ROOT / '.env')
    token = os.environ.get('RECYCLER_ADMIN_TOKEN', '')
    if not token:
        raise ValueError('Dashboard key missing')

    def request(path, data=None):
        req = Request('http://127.0.0.1:8787/api/' + path, data=data,
                      headers={'Authorization': 'Bearer ' + token, 'Content-Type': 'application/json'})
        with urlopen(req, timeout=35 if data else 5) as response:
            return json.load(response)

    for attempt in range(10):
        try:
            state = request('state')
            break
        except (URLError, OSError):
            if attempt == 9:
                raise
            time.sleep(0.3)

    def connection(destination):
        return request('connection', json.dumps({'destination': destination}).encode())

    mode, issues = assess(state, connection, now_utc())
    return {'healthy': not issues, 'mode': mode, 'issues': issues,
            'live': state['live'], 'paused': state['settings']['paused'],
            'articles': len(state['articles']), 'approved': sum(bool(r['enabled']) for r in state['articles']),
            'attempts_shown': len(state['history'])}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--record', action='store_true')
    args = parser.parse_args()
    try:
        result = check()
    except Exception:
        result = {'healthy': False, 'mode': 'Unavailable', 'issues': ['Dashboard check failed. Inspect service and configuration.']}
    result['checked_at'] = now_utc().isoformat()
    output = json.dumps(result)
    print(output)
    if args.record:
        temporary = ROOT / 'state/monitor.tmp'
        temporary.write_text(output)
        temporary.replace(ROOT / 'state/monitor.json')
        if (ROOT / 'state/healthchecks.enc').exists():
            from healthchecks_ping import deliver
            if not deliver(result['healthy']):
                print('Healthchecks.io delivery unsuccessful. Inspect the integration.', file=sys.stderr)
                return 1
    return 0 if result['healthy'] else 1


if __name__ == '__main__':
    raise SystemExit(main())
