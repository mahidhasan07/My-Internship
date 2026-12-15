<section class="hero">
    <div class="hero-text">
        <h1>Banking answers, any time.</h1>
        <p>Ask the Sonali Bank virtual assistant about deposits, loans and services, or find the nearest branch or ATM. It answers only from approved content and tells you when it does not know.</p>
        <div class="hero-actions">
            <a class="btn btn-primary" href="/chat">Start a chat</a>
            <a class="btn btn-ghost" href="/locator">Find a branch or ATM</a>
        </div>
    </div>
    <div class="hero-preview" aria-hidden="true">
        <div class="bubble bot">Hello! How can I help you today?</div>
        <div class="bubble user">How do I open a DPS?</div>
        <div class="bubble bot">You normally need your NID, two photos and a nominee's details...</div>
    </div>
</section>

<section class="features">
    <?php
    $cards = [
        ['Deposits', 'Savings, current, FDR and DPS accounts, and the documents you need.', 'How do I open a savings account?'],
        ['Loans', 'Personal, house building, SME and agriculture loans, and how to apply.', 'What documents do I need for a loan?'],
        ['Services', 'Cards, statements, Sonali eWallet, bill payment and reporting fraud.', 'I lost my debit card'],
        ['Branch & ATM', 'Find a branch or ATM by city or area.', 'ATM in Gulshan'],
    ];
    foreach ($cards as [$title, $text, $ask]): ?>
        <article class="feature">
            <h3><?= e($title) ?></h3>
            <p><?= e($text) ?></p>
            <a href="/chat?q=<?= urlencode($ask) ?>">Try: "<?= e($ask) ?>"</a>
        </article>
    <?php endforeach; ?>
</section>

<section class="how">
    <h2>How it works</h2>
    <ol class="steps">
        <li><strong>You ask</strong> a question in the chat window.</li>
        <li><strong>The PHP website</strong> checks it and sends it to the Python AI service.</li>
        <li><strong>The AI model</strong> (TF-IDF and logistic regression) picks the topic and its confidence.</li>
        <li><strong>You get</strong> an approved answer, a branch list, or a safe "I don't know".</li>
    </ol>
</section>
