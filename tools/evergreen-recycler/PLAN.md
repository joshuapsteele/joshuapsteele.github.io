# Evergreen Recycler improvements

Started December 24, 2026. Production runs on the droplet. Hugo deployment is separate.

## Decisions and measures

Keep daily posting, the 60-day cooldown, seven-day minimum age, seasonal priority, shuffle and the existing evergreen attribution tag. No variant tracking. In the 35 completed tagged shares through December 17, the median was four views. The top three articles drew 66 of 197 views. Five observations per weekday give little reason to drop weekends.

1. Detect configuration failures, destination mismatch, missed or rejected slots, blocked queues and empty inventory. Run independently of the worker. Show the latest check on the authenticated dashboard. Keep secrets and article text out of reports. Never retry a post from the monitor.
2. Compare morning and lunch in four 14-day blocks. Start January 4, 2027, Eastern time. Use 09:00 on Jan 4–17 and Feb 1–14, 12:30 on Jan 18–31 and Feb 15–28. Return to the regular time March 1. Keep one claim per day. Josh confirmed the dates on December 24. The trial is enabled.
3. Compare tagged views per article over the first two calendar days using the same Tinylytics time zone throughout. Count zeroes, report missed slots separately, compare median and mean by block, and repeat without the top three. Check seasonal mix and weekend balance. Keep mornings unless both lunch blocks improve the median and the result survives the outlier check. Treat the results as exploratory.
4. Grow from 81 year-round approvals toward 120–150 in reviewed batches. Start with essays about church and public ethics. Write three distinct, standalone teasers per article. Lead with a specific claim, question or personal stake. Keep the archive varied. Preserve seasonal slots and defer any Sunday preference until after the timing comparison. Require Josh's approval of exact text before loading.
5. Verify with simulated failures, timing boundaries, regression tests, a verified backup, and read-only production checks. Compare the last accepted slot, approvals and settings before and after deployment. No live test post.

## Follow-up

Review the monitor after the next scheduled window. Healthchecks.io handles failure and recovery email directly from hourly droplet signals. The Mac fallback is paused.

## Approved teasers

These two pieces deal with sensitive theological and pastoral questions. Both passed the live dry run on December 24. Josh approved both on December 24. The live read-back matched all six teasers.

<https://joshuapsteele.com/the-bible-is-clear/>

1. When I hear “the Bible is clear,” I want to ask, “Clear about what?” I’d start with what God has to say about how we treat the poor.
2. Mary sings about God sending the rich away empty. I wonder how often that line makes it into our conversations about biblical clarity.
3. I think we can admit how complicated it is to read the Bible and still say, without hedging, that God sides with the poor and oppressed.

<https://joshuapsteele.com/frustrated-with-church-join-the-club/>

1. What happens to a church when everyone who can see what’s wrong with it leaves?
2. “A club full of saints too afraid to admit that they are sinners.” Does that sound like a church you know?
3. I wrote this plea for frustrated Christians to stay in church back in 2016. I had to admit that I was part of the problem, too.

## Deployment record

December 24, 2026. Deployed the monitor and optional trial control to the droplet. The trial was initially off. The worker and hourly timer are active. The first monitor run passed at 09:54 Eastern. A verified database snapshot and previous app files are under ~/evergreen-recycler/state/before-monitor-20261224T145410 on the droplet. Settings, library and attempt checksums matched before and after. The last accepted post remained December 24. The public dashboard served the tested script and unauthenticated state requests returned 401.

Local verification passed 45 Python tests and 9 JavaScript tests, shell and JavaScript syntax checks, an isolated dashboard save, and a Hugo build with disclosure and rendered-site checks. The fall-back regression test caught a missed second local hour during development. Both occurrences now use the same daily claim.

December 24 follow-up. Enabled the January 4 start, checked all four block boundaries and the March 1 return, and verified 97 approvals. The hourly monitor passed with 61 attempts unchanged. Daily email triage was enabled on the Mac. No test email was sent.

December 24 cutover. Healthchecks.io reported delivery after the controlled failure at 10:45 Eastern and again after the real monitor recovered at 10:46. Confirmed the Codex automation is paused. No publishing attempts were added.
