<?php
/**
 * Site configuration. Values can be overridden with environment variables.
 */
return [
    'app_name'      => 'Sonali Bank Virtual Assistant',
    'chatbot_url'   => getenv('CHATBOT_URL') ?: 'http://127.0.0.1:8000',
    'db_path'       => __DIR__ . '/storage/app.sqlite',
    'locations_csv' => __DIR__ . '/Model/chatbot/data/branches.csv',
    // Dashboard login for the prototype. Change before showing it to anyone else.
    'admin_user'    => getenv('ADMIN_USER') ?: 'admin',
    'admin_pass'    => getenv('ADMIN_PASS') ?: 'sonali123',
];
