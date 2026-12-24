import importlib.util
import json
from pathlib import Path
import tempfile
import threading
import unittest
from datetime import datetime, timedelta, timezone
from http.client import HTTPConnection
from urllib.error import HTTPError, URLError
from unittest.mock import MagicMock, Mock, patch

SPEC = importlib.util.spec_from_file_location('recycler', Path(__file__).resolve().parents[1] / 'tools/evergreen-recycler/app.py')
app = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(app)
NOW = datetime(2026, 10, 12, 14, 0, tzinfo=timezone.utc)  # Monday, 10am Eastern
URL = 'https://joshuapsteele.com/my-custom-url/'
DEST = 'https://joshuapsteele.micro.blog/'


class RecyclerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = app.Store(Path(self.tmp.name) / 'state.sqlite3')
        self.store.import_articles([{'url': URL, 'title': 'A useful article', 'date_published': '2020-01-01T00:00:00Z'}])
        self.store.edit_article({'id': 1, 'enabled': True, 'variants': ['First angle', 'Second angle']})
        self.settings = dict(app.DEFAULTS, paused=False, destination=DEST)
        self.save_settings()
        self.client = Mock()
        self.client.config.return_value = {'destination': [{'uid': DEST}]}
        self.client.publish.return_value = ('accepted', 'https://social.joshuapsteele.com/teaser/', 'Accepted')

    def save_settings(self):
        with self.store.connect() as db:
            db.execute('UPDATE settings SET value=? WHERE id=1', (json.dumps(self.settings),))

    def tick(self, **kwargs):
        return app.tick(self.store, self.client, kwargs.get('moment', NOW), kwargs.get('live', True))

    def test_import_preserves_approval_and_variants_and_handles_custom_urls(self):
        self.store.import_articles([{'url': URL, 'title': 'Revised title', 'date_published': '2020-01-01T00:00:00Z'}])
        article = self.store.snapshot()['articles'][0]
        self.assertEqual(article['title'], 'Revised title')
        self.assertEqual(article['variants'], ['First angle', 'Second angle'])
        self.assertEqual(article['enabled'], 1)
        self.assertEqual(article['url'], URL)

    def test_import_excludes_drafts_future_and_notes(self):
        count = self.store.import_articles([
            {'permalink': 'https://joshuapsteele.com/note/', 'section': 'notes'},
            {'permalink': 'https://joshuapsteele.com/draft/', 'draft': 'true'},
            {'url': 'https://joshuapsteele.com/future/', 'title': 'Future', 'date_published': '2099-01-01T00:00:00Z'}])
        self.assertEqual(count, 0)

    def test_full_import_disables_missing_articles_but_partial_import_does_not(self):
        self.store.import_articles([])
        self.assertEqual(self.store.snapshot()['articles'][0]['present'], 1)
        self.store.import_articles([{'url': 'https://joshuapsteele.com/other/', 'title': 'Other', 'date': '2020-01-01'}], authoritative=True)
        self.assertEqual(next(a for a in self.store.snapshot()['articles'] if a['id'] == 1)['present'], 0)
        self.assertEqual(self.tick()['status'], 'empty')
        with self.assertRaises(ValueError):
            self.store.import_articles([], authoritative=True)

    def test_paused_and_dry_run_never_post_or_consume_slot(self):
        self.assertEqual(self.tick(live=False)['status'], 'dry-run')
        self.assertEqual(self.store.snapshot()['history'], [])
        self.settings['paused'] = True
        self.save_settings()
        self.assertEqual(self.tick()['status'], 'paused')
        self.client.publish.assert_not_called()

    def test_only_due_slots_and_no_catchup(self):
        for moment in [NOW - timedelta(minutes=1), NOW + timedelta(hours=1), NOW + timedelta(days=1)]:
            self.assertEqual(self.tick(moment=moment)['status'], 'outside-slot')
        self.client.publish.assert_not_called()

    def test_success_survives_restart_and_never_duplicates_slot(self):
        self.assertEqual(self.tick()['status'], 'accepted')
        restarted = app.Store(self.store.path)
        self.assertEqual(app.tick(restarted, self.client, NOW, True)['status'], 'already-claimed')
        self.assertEqual(self.client.publish.call_count, 1)
        self.assertEqual(restarted.snapshot()['articles'][0]['shares'], 1)

    def test_concurrent_workers_claim_only_once(self):
        results = []
        workers = [threading.Thread(target=lambda: results.append(self.tick()['status'])) for _ in range(2)]
        for worker in workers:
            worker.start()
        for worker in workers:
            worker.join()
        self.assertEqual(results.count('accepted'), 1)
        self.assertEqual(self.client.publish.call_count, 1)

    def test_cooldown_rotation_and_expiry(self):
        self.tick()
        self.assertEqual(self.tick(moment=NOW + timedelta(days=2))['status'], 'empty')
        # Exactly 91 days later is another Monday and exceeds the 90-day cooldown.
        self.tick(moment=NOW + timedelta(days=91, hours=1))
        self.assertTrue(self.client.publish.call_args.args[1].startswith('Second angle'))
        self.store.edit_article({'id': 1, 'enabled': True, 'variants': ['First angle'], 'expires': '2026-01-01'})
        self.assertEqual(self.tick(moment=NOW + timedelta(days=182))['status'], 'empty')

    def test_fairness_article_cooldown_applies_across_variants(self):
        self.store.import_articles([{'url': 'https://joshuapsteele.com/second/', 'title': 'Second', 'date': '2021-01-01'}])
        self.store.edit_article({'id': 2, 'enabled': True, 'variants': ['Another article']})
        self.tick()
        self.tick(moment=NOW + timedelta(days=2))
        self.assertIn('/second/', self.client.publish.call_args.args[1])

    def test_uncertain_outcome_blocks_all_slots_until_resolved(self):
        self.client.publish.return_value = ('uncertain', '', 'Timeout')
        self.assertEqual(self.tick()['status'], 'uncertain')
        self.assertEqual(self.tick(moment=NOW + timedelta(days=2))['status'], 'blocked')
        self.store.resolve({'id': 1, 'outcome': 'accepted'}, NOW + timedelta(minutes=5))
        self.assertEqual(self.store.snapshot()['articles'][0]['shares'], 1)
        self.assertEqual(self.tick(moment=NOW + timedelta(days=2))['status'], 'empty')
        with self.assertRaises(ValueError):
            self.store.resolve({'id': 1, 'outcome': 'accepted'})

    def test_crash_claim_cannot_be_reconciled_while_request_is_in_flight(self):
        with self.store.connect() as db:
            db.execute("INSERT INTO attempts(slot,article_id,created,status,content) VALUES (?,1,?,'sending','copy')", (NOW.date().isoformat(), NOW.isoformat()))
        self.assertEqual(self.tick()['status'], 'blocked')
        with self.assertRaises(ValueError):
            self.store.resolve({'id': 1, 'outcome': 'not-delivered'}, NOW)
        self.store.resolve({'id': 1, 'outcome': 'not-delivered'}, NOW + timedelta(minutes=6))
        self.assertEqual(self.tick()['status'], 'already-claimed')

    def test_rejected_request_does_not_retry_same_slot_or_start_cooldown(self):
        self.client.publish.return_value = ('rejected', '', 'HTTP 401')
        self.assertEqual(self.tick()['status'], 'rejected')
        self.assertEqual(self.tick()['status'], 'already-claimed')
        self.assertEqual(self.store.snapshot()['articles'][0]['shares'], 0)
        self.assertEqual(self.tick(moment=NOW + timedelta(days=2))['status'], 'rejected')

    def test_configuration_failure_does_not_claim_or_publish(self):
        self.client.config.return_value = {'destination': []}
        with self.assertRaises(ValueError):
            self.tick()
        self.assertEqual(self.store.snapshot()['history'], [])
        self.client.publish.assert_not_called()

    def test_seasonal_window_recurs_yearly_and_can_wrap_new_year(self):
        edit = {'id': 1, 'enabled': True, 'variants': ['First angle']}
        self.store.edit_article(dict(edit, season_start='11-27', season_end='12-24'))
        self.assertEqual(self.tick()['status'], 'empty')  # October 12 is out of season.
        with patch.object(app, 'now_utc', return_value=NOW):
            self.assertIsNone(self.store.snapshot()['next']['article'])
        # An edit without season fields keeps the stored window.
        self.store.edit_article(edit)
        self.assertEqual(self.store.snapshot()['articles'][0]['season_start'], '11-27')
        advent = datetime(2026, 11, 30, 15, 0, tzinfo=timezone.utc)  # Monday, 10am Eastern
        self.assertEqual(self.tick(moment=advent)['status'], 'accepted')
        january = datetime(2028, 1, 3, 15, 0, tzinfo=timezone.utc)  # A Monday, past the cooldown
        self.assertEqual(self.tick(moment=january)['status'], 'empty')
        self.assertEqual(self.tick(moment=datetime(2028, 11, 27, 15, 0, tzinfo=timezone.utc))['status'], 'accepted')
        day = app.date
        self.assertTrue(app.in_season('12-26', '01-06', day(2027, 1, 2)))
        self.assertTrue(app.in_season('12-26', '01-06', day(2026, 12, 30)))
        self.assertFalse(app.in_season('12-26', '01-06', day(2026, 6, 1)))
        self.assertTrue(app.in_season('02-20', '02-29', day(2027, 2, 28)))  # No leap day in 2027.
        self.store.edit_article(dict(edit, season_start='', season_end=''))
        self.assertEqual(self.store.snapshot()['articles'][0]['season_end'], '')
        for start, end in [('11-27', ''), ('13-01', '12-24'), ('1-1', '2-2'), ('02-30', '03-01'),
                           ('easter', ''), ('easter3', 'easter+5'), ('pentecost', 'easter'), ('advent+1000', 'advent')]:
            with self.assertRaises(ValueError):
                self.store.edit_article(dict(edit, season_start=start, season_end=end))

    def test_shuffle_varies_by_day_matches_preview_and_respects_cooldown(self):
        self.store.import_articles([{'url': 'https://joshuapsteele.com/post-%d/' % n, 'title': 'Post %d' % n,
                                     'date': '2021-01-01'} for n in range(2, 9)])
        for n in range(2, 9):
            self.store.edit_article({'id': n, 'enabled': True, 'variants': ['Teaser %d' % n]})
        self.settings.update(shuffle=True, weekdays=list(range(7)))
        self.save_settings()
        with self.store.connect() as db:
            first = {(NOW + timedelta(days=d)).date(): self.store.eligible(db, self.settings, NOW + timedelta(days=d))[0]['id']
                     for d in range(14)}
            again = self.store.eligible(db, self.settings, NOW + timedelta(minutes=30))[0]['id']
        self.assertEqual(again, first[NOW.date()])  # Stable within a day, so the preview is honest.
        self.assertGreater(len(set(first.values())), 2)  # Not simply the oldest article every day.
        shared = []
        for d in range(8):
            self.assertEqual(self.tick(moment=NOW + timedelta(days=d))['status'], 'accepted')
            shared.append(self.client.publish.call_args.args[1])
        self.assertEqual(len(set(shared)), 8)  # Cooldown still prevents repeats.
        self.assertEqual(self.tick(moment=NOW + timedelta(days=8))['status'], 'empty')

    def test_seasons_can_follow_easter_and_advent(self):
        day = app.date
        self.assertEqual([app.easter(y) for y in (2024, 2026, 2027, 2038)],
                         [day(2024, 3, 31), day(2026, 4, 5), day(2027, 3, 28), day(2038, 4, 25)])
        self.assertEqual(app.season_date('easter-46', 2027), day(2027, 2, 10))  # Ash Wednesday
        self.assertEqual(app.season_date('easter+49', 2027), day(2027, 5, 16))  # Pentecost
        self.assertEqual([app.season_date('advent', y) for y in (2026, 2027, 2028)],
                         [day(2026, 11, 29), day(2027, 11, 28), day(2028, 12, 3)])
        self.assertTrue(app.in_season('easter-3', 'easter-3', day(2027, 3, 25)))  # Maundy Thursday
        self.assertFalse(app.in_season('easter-3', 'easter-3', day(2026, 3, 25)))
        self.assertTrue(app.in_season('advent', '01-05', day(2027, 1, 3)))
        self.assertFalse(app.in_season('advent', '01-05', day(2026, 11, 28)))
        edit = {'id': 1, 'enabled': True, 'variants': ['First angle']}
        self.store.edit_article(dict(edit, season_start='advent+7', season_end='advent+13'))
        self.assertEqual(self.tick(moment=datetime(2026, 11, 30, 15, 0, tzinfo=timezone.utc))['status'], 'empty')
        self.assertEqual(self.tick(moment=datetime(2026, 12, 7, 15, 0, tzinfo=timezone.utc))['status'], 'accepted')

    def test_shared_links_carry_the_analytics_tag_within_the_length_budget(self):
        self.tick()
        self.assertTrue(self.client.publish.call_args.args[1].endswith('\n\n' + URL + app.LINK_TAG))
        self.assertEqual(self.store.snapshot()['link_tag'], '?ref=evergreen')
        room = 280 - len('\n\n' + URL + app.LINK_TAG)
        app.validate_variants(['x' * room], URL)
        with self.assertRaises(ValueError):
            app.validate_variants(['x' * (room + 1)], URL)

    def test_shuffle_posts_in_season_articles_before_year_round_ones(self):
        self.store.import_articles([{'url': 'https://joshuapsteele.com/post-%d/' % n, 'title': 'Post %d' % n,
                                     'date': '2021-01-01'} for n in range(2, 30)])
        for n in range(2, 30):
            self.store.edit_article({'id': n, 'enabled': True, 'variants': ['Teaser %d' % n]})
        self.store.edit_article({'id': 17, 'enabled': True, 'variants': ['Seasonal'],
                                 'season_start': '12-28', 'season_end': '12-30'})
        self.settings.update(shuffle=True, weekdays=list(range(7)))
        self.save_settings()
        day = datetime(2026, 12, 27, 15, 0, tzinfo=timezone.utc)
        self.tick(moment=day)
        self.assertNotIn('Seasonal', self.client.publish.call_args.args[1])
        self.tick(moment=day + timedelta(days=1))
        self.assertIn('Seasonal', self.client.publish.call_args.args[1])
        self.tick(moment=day + timedelta(days=2))  # Cooldown: it posts once per window.
        self.assertNotIn('Seasonal', self.client.publish.call_args.args[1])

    def test_older_database_gains_season_columns_and_new_settings(self):
        path = Path(self.tmp.name) / 'old.sqlite3'
        import sqlite3
        db = sqlite3.connect(path)
        db.executescript("""CREATE TABLE settings (id INTEGER PRIMARY KEY CHECK(id=1), value TEXT NOT NULL);
          CREATE TABLE articles (id INTEGER PRIMARY KEY, url TEXT UNIQUE NOT NULL, title TEXT NOT NULL,
            published TEXT NOT NULL, variants TEXT NOT NULL DEFAULT '[]', enabled INTEGER NOT NULL DEFAULT 0,
            expires TEXT NOT NULL DEFAULT '', last_shared TEXT, shares INTEGER NOT NULL DEFAULT 0,
            present INTEGER NOT NULL DEFAULT 1);""")
        old = {k: v for k, v in self.settings.items() if k != 'shuffle'}
        db.execute('INSERT INTO settings VALUES (1, ?)', (json.dumps(old),))
        db.execute("INSERT INTO articles(url,title,published,variants,enabled) VALUES (?,?,?,?,1)",
                   (URL, 'Old', '2020-01-01T00:00:00+00:00', '["Kept"]'))
        db.commit(); db.close()
        snapshot = app.Store(path).snapshot()
        self.assertIs(snapshot['settings']['shuffle'], False)
        self.assertEqual(snapshot['settings']['destination'], DEST)
        self.assertEqual(snapshot['articles'][0]['season_start'], '')
        self.assertEqual(snapshot['next']['article']['title'], 'Old')
        app.validate_settings(snapshot['settings'])

    def test_validation_protects_content_and_settings(self):
        for url in ['http://joshuapsteele.com/post/', 'https://evil.com/post/', 'https://joshuapsteele.com@evil.com/post/']:
            with self.assertRaises(ValueError):
                app.canonical_url(url)
        for variants in [[], ['x' * 280], ['one\ntwo']]:
            with self.assertRaises(ValueError):
                app.validate_variants(variants, URL)
        with self.assertRaises(ValueError):
            app.validate_settings(dict(self.settings, weekdays=[7]))
        with self.assertRaises(ValueError):
            app.validate_settings(dict(self.settings, cooldown_days=0))
        with self.assertRaises(ValueError):
            app.validate_settings(dict(self.settings, shuffle='yes'))

    def test_dst_fall_back_slot_is_only_claimed_once_per_local_date(self):
        settings = dict(self.settings, weekdays=[6], time='01:30')
        first = datetime(2026, 11, 1, 5, 30, tzinfo=timezone.utc)
        second = datetime(2026, 11, 1, 6, 30, tzinfo=timezone.utc)
        self.assertEqual(app.due_slot(settings, first), '2026-11-01')
        self.assertEqual(app.due_slot(settings, second), '2026-11-01')

    def test_nonexistent_spring_forward_slot_is_skipped(self):
        settings = dict(self.settings, weekdays=[6], time='02:30')
        moment = datetime(2026, 3, 8, 7, 30, tzinfo=timezone.utc)
        self.assertIsNone(app.due_slot(settings, moment))

    def test_recent_article_is_excluded(self):
        with self.store.connect() as db:
            db.execute('UPDATE articles SET published=? WHERE id=1', ((NOW - timedelta(days=1)).isoformat(),))
        self.assertEqual(self.tick()['status'], 'empty')


class MicroblogTests(unittest.TestCase):
    def test_request_is_untitled_html_with_explicit_destination_and_escaped_copy(self):
        client = app.Microblog('secret-token')
        client.opener = MagicMock()
        response = client.opener.open.return_value.__enter__.return_value
        response.status = 201
        response.headers = {'Location': 'https://social.joshuapsteele.com/post/'}
        status, url, _ = client.publish(DEST, '<script> & thoughts\n\n' + URL)
        self.assertEqual(status, 'accepted')
        request = client.opener.open.call_args.args[0]
        payload = json.loads(request.data)
        self.assertEqual(payload['mp-destination'], DEST)
        self.assertNotIn('name', payload['properties'])
        self.assertIn('&lt;script&gt; &amp;', payload['properties']['content'][0]['html'])
        self.assertIn(URL, payload['properties']['content'][0]['html'])

    def test_timeout_and_server_errors_are_uncertain(self):
        client = app.Microblog('secret-token')
        for error in [TimeoutError(), URLError('timeout'), HTTPError(app.MICROPUB, 500, 'error', {}, None)]:
            client.opener = Mock()
            client.opener.open.side_effect = error
            self.assertEqual(client.publish(DEST, 'Teaser\n\n' + URL)[0], 'uncertain')
        client.opener.open.side_effect = HTTPError(app.MICROPUB, 401, 'unauthorized', {}, None)
        self.assertEqual(client.publish(DEST, 'Teaser\n\n' + URL)[0], 'rejected')


class DashboardTests(unittest.TestCase):
    def test_api_authentication_and_no_credential_disclosure(self):
        with tempfile.TemporaryDirectory() as tmp:
            store = app.Store(Path(tmp) / 'db.sqlite3')
            token = 'dashboard-key-with-enough-length'
            server = app.ThreadingHTTPServer(('127.0.0.1', 0), app.handler_for(store, token))
            worker = threading.Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                connection = HTTPConnection('127.0.0.1', server.server_port)
                connection.request('GET', '/api/state')
                self.assertEqual(connection.getresponse().status, 401)
                connection.close()
                connection = HTTPConnection('127.0.0.1', server.server_port)
                connection.request('GET', '/api/state', headers={'Authorization': 'Bearer ' + token})
                response = connection.getresponse()
                body = response.read().decode()
                self.assertEqual(response.status, 200)
                self.assertNotIn(token, body)
                self.assertEqual(response.getheader('Cache-Control'), 'no-store')
                connection.close()
            finally:
                server.shutdown()
                server.server_close()
                worker.join()


class StartupTests(unittest.TestCase):
    def test_missing_key_reports_the_specific_setup_instruction(self):
        import os
        import subprocess
        import sys
        with tempfile.TemporaryDirectory() as tmp:
            env = dict(os.environ)
            env.pop('RECYCLER_ADMIN_TOKEN', None)
            result = subprocess.run([sys.executable, str(Path(app.__file__)),
                                     '--env-file', str(Path(tmp) / 'missing.env'),
                                     '--db', str(Path(tmp) / 'db.sqlite3'), 'serve'],
                                    env=env, capture_output=True, text=True, timeout=5)
            self.assertEqual(result.returncode, 1)
            self.assertIn('Set RECYCLER_ADMIN_TOKEN', result.stderr)
            self.assertNotIn('Configuration or connection error', result.stderr)

    def test_env_file_loads_quoted_values_without_overriding_exports(self):
        import os
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / '.env'
            path.write_text('RECYCLER_ADMIN_TOKEN="fixture-dashboard-access-key"\n'
                            'MICROBLOG_TOKEN=fixture-microblog-token\n'
                            'RECYCLER_LIVE=0 # stay in preview\n'
                            'RECYCLER_DB="a path with spaces.sqlite3"\n')
            with patch.dict(os.environ, {'MICROBLOG_TOKEN': 'explicit-export'}, clear=True):
                app.load_env(path)
                self.assertEqual(os.environ['RECYCLER_ADMIN_TOKEN'], 'fixture-dashboard-access-key')
                self.assertEqual(os.environ['MICROBLOG_TOKEN'], 'explicit-export')
                self.assertEqual(os.environ['RECYCLER_LIVE'], '0')
                self.assertEqual(os.environ['RECYCLER_DB'], 'a path with spaces.sqlite3')

    def test_malformed_env_reports_line_number_without_disclosing_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / '.env'
            path.write_text('MICROBLOG_TOKEN="secret-not-closed\n')
            with self.assertRaises(ValueError) as error:
                app.load_env(path)
            self.assertIn('line 1', str(error.exception))
            self.assertNotIn('secret-not-closed', str(error.exception))


class MonitorTests(unittest.TestCase):
    def setUp(self):
        spec = importlib.util.spec_from_file_location('monitor', Path(app.__file__).with_name('healthcheck.py'))
        self.monitor = importlib.util.module_from_spec(spec)
        with patch.dict('sys.modules', {'app': app}):
            spec.loader.exec_module(self.monitor)
        self.settings = dict(app.DEFAULTS, paused=False, destination=DEST, weekdays=list(range(7)))
        self.state = dict(live=True, settings=self.settings, history=[dict(slot='2026-10-11', status='accepted')],
                          next={'article': {'id': 1}})
        self.connection = Mock(return_value={'destinations': [{'uid': DEST}]})

    def issues(self, minutes=0):
        return self.monitor.assess(self.state, self.connection, NOW + timedelta(minutes=minutes))[1]

    def test_grace_then_miss_and_recovery(self):
        self.assertEqual(self.issues(59), [])
        self.assertIn('missed', self.issues(60)[0])
        self.state['history'].insert(0, dict(slot='2026-10-12', status='accepted'))
        self.assertEqual(self.issues(61), [])
        self.connection.assert_called_with(DEST)

    def test_missing_destination_and_redacted_failure(self):
        self.connection.return_value = {'destinations': []}
        self.assertIn('destination', self.issues()[0])
        self.connection.side_effect = URLError('private response')
        self.assertIn('configuration failed', self.issues()[0])
        self.assertNotIn('private response', str(self.issues()))

    def test_pause_and_dry_run_skip_remote_checks(self):
        self.settings['paused'] = True
        self.assertFalse(self.issues(80))
        self.settings['paused'] = False
        self.state['live'] = False
        self.assertFalse(self.issues(80))
        self.connection.assert_not_called()

    def test_blocked_empty_and_rejected(self):
        self.state['next']['article'] = None
        self.state['history'].insert(0, dict(slot='2026-10-12', status='rejected'))
        self.state['history'].append(dict(slot='2026-10-10', status='uncertain'))
        self.assertEqual(len(self.issues()), 3)

    def test_trial_boundaries_and_return_to_baseline(self):
        self.settings.update(time='09:00', trial_start='2027-01-04')
        app.validate_settings(self.settings)
        for day in range(-1, 58):
            start = datetime(2027, 1, 4, 14, tzinfo=timezone.utc) + timedelta(days=day)
            lunch = start + timedelta(hours=3, minutes=30)
            use_lunch = 14 <= day < 28 or 42 <= day < 56
            self.assertEqual(bool(app.due_slot(self.settings, start)), not use_lunch)
            self.assertEqual(bool(app.due_slot(self.settings, lunch)), use_lunch)
        self.settings['trial_start'] = ''
        self.assertEqual(app.posting_time(self.settings, datetime(2027, 1, 18).date()), '09:00')
        with self.assertRaises(ValueError):
            app.validate_settings(dict(self.settings, trial_start='2027-02-30'))


class BackupTests(unittest.TestCase):
    def test_backup_preserves_state_and_history_and_prunes_only_its_own_snapshots(self):
        spec = importlib.util.spec_from_file_location('recycler_backup', Path(app.__file__).with_name('backup.py'))
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            store = app.Store(root / 'recycler.sqlite3')
            store.import_articles([{'url': URL, 'title': 'An article', 'date': '2020-01-01'}])
            with store.connect() as db:
                db.execute("INSERT INTO attempts(slot,article_id,created,status,content) VALUES ('2026-10-13',1,?,'accepted','copy')", (NOW.isoformat(),))
            folder = root / 'backups'
            folder.mkdir()
            unrelated = folder / 'keep-this-file.sqlite3'
            unrelated.write_text('preserve')
            for _ in range(3):
                snapshot = module.backup(store.path, folder, keep=2)
            with app.sqlite3.connect(snapshot) as db:
                self.assertEqual(db.execute('SELECT url FROM articles').fetchone()[0], URL)
                self.assertEqual(db.execute('SELECT status FROM attempts').fetchone()[0], 'accepted')
            self.assertEqual(len(list(folder.glob('recycler-*.sqlite3'))), 2)
            self.assertEqual(unrelated.read_text(), 'preserve')
            self.assertEqual(snapshot.stat().st_mode & 0o777, 0o600)
