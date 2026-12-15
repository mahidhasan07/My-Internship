</main>
<footer class="footer">
    <p>Built by Md. Mahid Hasan Remon, Intern (Software Development), Information Technology Division, Sonali Bank PLC.</p>
    <p>AI chatbot prototype for the CSC 4299 internship, AIUB. Answers and locations are sample content.</p>
</footer>
<script src="/Asset/js/app.js"></script>
<?php if (in_array($active, ['chat', 'locator', 'dashboard'], true)): ?>
<script src="/Asset/js/<?= e($active) ?>.js"></script>
<?php endif; ?>
</body>
</html>
