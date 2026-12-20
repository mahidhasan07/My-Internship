<section class="locator">
    <h1>Branch &amp; ATM finder</h1>
    <p class="lead">Search the sample directory by city, area or name.</p>

    <form id="locator-form" class="locator-filters">
        <input id="loc-q" name="q" placeholder="Area or name, e.g. Gulshan">
        <select id="loc-city" name="city">
            <option value="">All cities</option>
            <?php foreach ($cities as $city): ?>
                <option value="<?= e($city) ?>"><?= e($city) ?></option>
            <?php endforeach; ?>
        </select>
        <div class="segmented" role="group" aria-label="Type">
            <label><input type="radio" name="type" value="" checked> All</label>
            <label><input type="radio" name="type" value="branch"> Branches</label>
            <label><input type="radio" name="type" value="atm"> ATMs</label>
        </div>
    </form>

    <p id="loc-count" class="muted"><?= count($locations) ?> results</p>
    <div id="loc-results" class="loc-grid">
        <?php foreach ($locations as $loc): ?>
            <article class="loc-card">
                <span class="tag tag-<?= e($loc['type']) ?>"><?= $loc['type'] === 'atm' ? 'ATM' : 'Branch' ?></span>
                <h3><?= e($loc['name']) ?></h3>
                <p><?= e($loc['address']) ?></p>
                <small><?= e($loc['area']) ?>, <?= e($loc['city']) ?></small>
            </article>
        <?php endforeach; ?>
    </div>
</section>
