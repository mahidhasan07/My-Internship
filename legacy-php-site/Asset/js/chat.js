// Chat page: sends questions to /api/chat and shows the replies.
(function () {
    const panel = document.querySelector('.chat-panel');
    const log = document.getElementById('chat-log');
    const form = document.getElementById('chat-form');
    const input = document.getElementById('chat-input');
    const button = form.querySelector('button');
    const status = document.getElementById('chat-status');
    const csrf = panel.dataset.csrf;
    const welcome = log.innerHTML;

    function addMessage(text, who, meta) {
        const el = document.createElement('div');
        el.className = 'msg ' + who;
        el.innerHTML = '<p>' + escapeHtml(text) + '</p>' + (meta ? '<span class="meta">' + escapeHtml(meta) + '</span>' : '');
        log.appendChild(el);
        log.scrollTop = log.scrollHeight;
        return el;
    }

    function showTyping() {
        const el = document.createElement('div');
        el.className = 'msg bot typing';
        el.innerHTML = '<span></span><span></span><span></span>';
        log.appendChild(el);
        log.scrollTop = log.scrollHeight;
        return el;
    }

    async function send(text) {
        text = text.trim();
        if (!text) return;
        addMessage(text, 'user');
        input.value = '';
        button.disabled = true;
        const typing = showTyping();
        try {
            const res = await fetch('/api/chat', {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRF-Token': csrf },
                body: JSON.stringify({ message: text })
            });
            const data = await res.json();
            typing.remove();
            if (!res.ok) {
                addMessage(data.error || 'Something went wrong.', 'error');
                return;
            }
            const meta = data.intent === 'offline' ? '' :
                'Topic: ' + data.intent + ' · confidence ' + Math.round(data.confidence * 100) + '% · ' + data.latency_ms + ' ms';
            addMessage(data.answer, data.online === false ? 'error' : 'bot', meta);
            status.textContent = data.online === false ? 'Offline' : 'Online';
        } catch (err) {
            typing.remove();
            addMessage('Could not reach the server. Please check your connection.', 'error');
        } finally {
            button.disabled = false;
            input.focus();
        }
    }

    form.addEventListener('submit', (e) => { e.preventDefault(); send(input.value); });
    document.querySelectorAll('.chip').forEach((chip) => chip.addEventListener('click', () => send(chip.textContent)));
    document.getElementById('chat-clear').addEventListener('click', () => { log.innerHTML = welcome; input.focus(); });

    // Questions linked from the home page, e.g. /chat?q=What+is+DPS
    const q = new URLSearchParams(location.search).get('q');
    if (q) send(q);
})();
