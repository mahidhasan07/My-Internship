// Dashboard: draws the bar charts and refreshes the numbers every 15 seconds.
(function () {
    function drawBars(el, items, labelKey) {
        const max = Math.max(1, ...items.map((i) => Number(i.n)));
        el.innerHTML = items.length ? items.map((i) =>
            '<div class="bar-row"><span>' + escapeHtml(i[labelKey]) + '</span>' +
            '<div class="bar-track"><div class="bar-fill" style="width:' + (Number(i.n) / max * 100) + '%"></div></div>' +
            '<span class="n">' + Number(i.n) + '</span></div>').join('') : '<p class="muted">No data yet.</p>';
    }

    const intentEl = document.getElementById('intent-bars');
    const dayEl = document.getElementById('day-bars');
    drawBars(intentEl, JSON.parse(intentEl.dataset.items), 'intent');
    drawBars(dayEl, JSON.parse(dayEl.dataset.items), 'day');

    async function refresh() {
        const res = await fetch('/api/dashboard');
        if (!res.ok) return;
        const s = await res.json();
        document.getElementById('k-total').textContent = s.total;
        document.getElementById('k-sessions').textContent = s.sessions;
        document.getElementById('k-fallback').textContent = s.fallback_rate + '%';
        document.getElementById('k-conf').textContent = s.avg_confidence + '%';
        document.getElementById('k-latency').textContent = s.avg_latency + ' ms';
        const svc = document.getElementById('svc-status');
        svc.className = 'status ' + (s.online ? 'ok' : 'down');
        svc.textContent = 'AI service ' + (s.online ? 'online' : 'offline');
        drawBars(intentEl, s.by_intent, 'intent');
        drawBars(dayEl, s.by_day.slice().reverse(), 'day');
        document.getElementById('recent-rows').innerHTML = s.recent.map((r) =>
            '<tr><td>' + escapeHtml(r.created_at) + '</td><td>' + escapeHtml(r.question) + '</td>' +
            '<td><span class="tag tag-' + escapeHtml(r.intent) + '">' + escapeHtml(r.intent) + '</span></td>' +
            '<td>' + Math.round(r.confidence * 100) + '%</td><td>' + escapeHtml(r.latency_ms) + ' ms</td></tr>').join('');
        document.getElementById('unanswered').innerHTML = s.unanswered.length
            ? s.unanswered.map((u) => '<li>' + escapeHtml(u.question) + ' <small class="muted">' + escapeHtml(u.created_at) + '</small></li>').join('')
            : '<li class="muted">None so far.</li>';
    }
    setInterval(refresh, 15000);
})();
