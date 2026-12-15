<section class="login-card">
    <h1>Staff login</h1>
    <p class="muted">The dashboard shows chatbot usage and unanswered questions.</p>
    <?php if ($error): ?>
        <div class="alert"><?= e($error) ?></div>
    <?php endif; ?>
    <form method="post" action="/login">
        <input type="hidden" name="csrf" value="<?= e($csrf) ?>">
        <label>Username <input name="username" required autocomplete="username"></label>
        <label>Password <input type="password" name="password" required autocomplete="current-password"></label>
        <button class="btn btn-primary" type="submit">Log in</button>
    </form>
</section>
