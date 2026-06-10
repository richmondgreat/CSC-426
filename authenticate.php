<?php
session_start();

// Dummy user database (In production, use a real database)
$valid_users = [
    'admin' => 'password123',
    'sammy' => 'sammy01$$',
];

if ($_SERVER['REQUEST_METHOD'] === 'POST') {
    $username = trim($_POST['username'] ?? '');
    $password = $_POST['password'] ?? '';

    // Server-side validation
    $errors = [];
    
    if (empty($username)) {
        $errors[] = 'Username is required';
    } elseif (strlen($username) < 3) {
        $errors[] = 'Username must be at least 3 characters';
    }
    
    if (empty($password)) {
        $errors[] = 'Password is required';
    } elseif (strlen($password) < 4) {
        $errors[] = 'Password must be at least 4 characters';
    }

    if (!empty($errors)) {
        // Redirect back with error
        header('Location: index.html?error=validation');
        exit();
    }

    // Check credentials
    if (isset($valid_users[$username]) && $valid_users[$username] === $password) {
        // Successful login
        $_SESSION['username'] = $username;
        $_SESSION['logged_in'] = true;
        header('Location: dashboard.html');
        exit();
    } else {
        // Invalid credentials
        header('Location: index.html?error=invalid');
        exit();
    }
} else {
    // Not a POST request
    header('Location: index.html');
    exit();
}
?>