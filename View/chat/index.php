<section class="chat-shell">
    <aside class="chat-side">
        <h2>Quick questions</h2>
        <div class="chips">
            <button class="chip">What is DPS?</button>
            <button class="chip">How to open a savings account</button>
            <button class="chip">Home loan information</button>
            <button class="chip">I lost my card</button>
            <button class="chip">How to pay utility bills</button>
            <button class="chip">ATM in Gulshan</button>
            <button class="chip">Branch in Bogura</button>
        </div>
        <p class="safety">The assistant will never ask for your PIN, password, OTP or card number.</p>
    </aside>

    <div class="chat-panel" data-csrf="<?= e($csrf) ?>">
        <div class="chat-head">
            <span class="avatar" aria-hidden="true">SB</span>
            <div>
                <strong>Virtual Assistant</strong>
                <small id="chat-status">Online</small>
            </div>
            <button id="chat-clear" class="btn btn-small btn-ghost" type="button">Clear</button>
        </div>
        <div id="chat-log" class="chat-log" aria-live="polite">
            <div class="msg bot">
                <p>Hello! I am the Sonali Bank virtual assistant. Ask me about deposits, loans, services, or branch and ATM locations.</p>
            </div>
        </div>
        <form id="chat-form" class="chat-form" autocomplete="off">
            <label for="chat-input" class="sr-only">Your question</label>
            <input id="chat-input" name="message" maxlength="500" placeholder="Type your question..." required>
            <button class="btn btn-primary" type="submit">Send</button>
        </form>
    </div>
</section>
