<section class="dash">
    <div class="dash-head">
        <h1>Chatbot dashboard</h1>
        <span id="svc-status" class="status <?= $online ? 'ok' : 'down' ?>">
            AI service <?= $online ? 'online' : 'offline' ?>
        </span>
    </div>

    <div class="kpis">
        <div class="kpi"><span>Total questions</span><strong id="k-total"><?= $stats['total'] ?></strong></div>
        <div class="kpi"><span>Chat sessions</span><strong id="k-sessions"><?= $stats['sessions'] ?></strong></div>
        <div class="kpi"><span>Fallback rate</span><strong id="k-fallback"><?= $stats['fallback_rate'] ?>%</strong></div>
        <div class="kpi"><span>Avg. confidence</span><strong id="k-conf"><?= $stats['avg_confidence'] ?>%</strong></div>
        <div class="kpi"><span>Avg. reply time</span><strong id="k-latency"><?= $stats['avg_latency'] ?> ms</strong></div>
        <div class="kpi"><span>Branches / ATMs</span><strong><?= (int) ($locations['branch'] ?? 0) ?> / <?= (int) ($locations['atm'] ?? 0) ?></strong></div>
    </div>

    <div class="dash-grid">
        <div class="panel">
            <h2>Questions by topic</h2>
            <div id="intent-bars" class="bars" data-items='<?= e(json_encode($stats['by_intent'])) ?>'></div>
        </div>
        <div class="panel">
            <h2>Questions per day (last 7 days)</h2>
            <div id="day-bars" class="bars" data-items='<?= e(json_encode(array_reverse($stats['by_day']))) ?>'></div>
        </div>
        <div class="panel wide">
            <h2>Recent questions <small class="muted">(personal data masked)</small></h2>
            <table class="table">
                <thead><tr><th>Time</th><th>Question</th><th>Topic</th><th>Confidence</th><th>Reply time</th></tr></thead>
                <tbody id="recent-rows">
                <?php foreach ($stats['recent'] as $r): ?>
                    <tr>
                        <td><?= e($r['created_at']) ?></td>
                        <td><?= e($r['question']) ?></td>
                        <td><span class="tag tag-<?= e($r['intent']) ?>"><?= e($r['intent']) ?></span></td>
                        <td><?= round($r['confidence'] * 100) ?>%</td>
                        <td><?= e($r['latency_ms']) ?> ms</td>
                    </tr>
                <?php endforeach; ?>
                <?php if (!$stats['recent']): ?>
                    <tr><td colspan="5" class="muted">No questions yet. Try the chat first.</td></tr>
                <?php endif; ?>
                </tbody>
            </table>
        </div>
        <div class="panel wide">
            <h2>Unanswered questions <small class="muted">(add these to the training data)</small></h2>
            <ul id="unanswered" class="plain-list">
                <?php foreach ($stats['unanswered'] as $u): ?>
                    <li><?= e($u['question']) ?> <small class="muted"><?= e($u['created_at']) ?></small></li>
                <?php endforeach; ?>
                <?php if (!$stats['unanswered']): ?><li class="muted">None so far.</li><?php endif; ?>
            </ul>
        </div>
    </div>
</section>
