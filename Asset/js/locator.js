// Branch & ATM finder: live filtering through /api/locations.
(function () {
    const form = document.getElementById('locator-form');
    const results = document.getElementById('loc-results');
    const count = document.getElementById('loc-count');
    let timer;

    function card(loc) {
        const label = loc.type === 'atm' ? 'ATM' : 'Branch';
        return '<article class="loc-card"><span class="tag tag-' + escapeHtml(loc.type) + '">' + label + '</span>' +
            '<h3>' + escapeHtml(loc.name) + '</h3><p>' + escapeHtml(loc.address) + '</p>' +
            '<small>' + escapeHtml(loc.area) + ', ' + escapeHtml(loc.city) + '</small></article>';
    }

    async function search() {
        const params = new URLSearchParams(new FormData(form));
        const res = await fetch('/api/locations?' + params.toString());
        const data = await res.json();
        results.innerHTML = data.results.map(card).join('') || '<p class="muted">No locations match your search.</p>';
        count.textContent = data.results.length + ' result' + (data.results.length === 1 ? '' : 's');
    }

    form.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(search, 200); });
    form.addEventListener('submit', (e) => { e.preventDefault(); search(); });
})();
