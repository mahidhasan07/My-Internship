<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title><?= e($pageTitle) ?> | <?= e($appName) ?></title>
    <link rel="stylesheet" href="/Asset/css/base.css">
    <link rel="stylesheet" href="/Asset/css/layout.css">
    <link rel="stylesheet" href="/Asset/css/<?= e($active) ?>.css">
</head>
<body class="page-<?= e($active) ?>">
<div class="notice">Internship prototype with sample data. Not an official Sonali Bank service. Never share your PIN, password or OTP.</div>
<header class="topbar">
    <a class="brand" href="/">
        <span class="brand-mark" aria-hidden="true">SB</span>
        <span>Sonali Bank <small>Virtual Assistant</small></span>
    </a>
    <button class="menu-toggle" aria-label="Open menu" aria-expanded="false">&#9776;</button>
    <nav class="nav">
        <a href="/" class="<?= $active === 'home' ? 'active' : '' ?>">Home</a>
        <a href="/chat" class="<?= $active === 'chat' ? 'active' : '' ?>">Chat</a>
        <a href="/locator" class="<?= $active === 'locator' ? 'active' : '' ?>">Branch &amp; ATM</a>
        <?php if ($isAdmin): ?>
            <a href="/dashboard" class="<?= $active === 'dashboard' ? 'active' : '' ?>">Dashboard</a>
            <a href="/logout">Log out</a>
        <?php else: ?>
            <a href="/login" class="<?= $active === 'auth' ? 'active' : '' ?>">Staff login</a>
        <?php endif; ?>
    </nav>
</header>
<main class="container">
