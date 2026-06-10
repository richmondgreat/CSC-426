document.addEventListener('DOMContentLoaded', function() {
    const form = document.getElementById('loginForm');
    const usernameInput = document.getElementById('username');
    const passwordInput = document.getElementById('password');
    const resetBtn = document.getElementById('resetBtn');
    const formMessage = document.getElementById('formMessage');

    // Check for URL parameters (error/success from PHP)
    const urlParams = new URLSearchParams(window.location.search);
    const error = urlParams.get('error');
    const success = urlParams.get('success');

    if (error === 'invalid') {
        showMessage('Invalid username or password. Please try again.', 'error');
    } else if (success === 'loggedout') {
        showMessage('You have been logged out successfully.', 'success');
    }

    // Real-time validation
    usernameInput.addEventListener('input', validateUsername);
    passwordInput.addEventListener('input', validatePassword);

    function validateUsername() {
        const username = usernameInput.value.trim();
        const errorSpan = document.getElementById('usernameError');
        
        if (username === '') {
            errorSpan.textContent = 'Username is required';
            return false;
        } else if (username.length < 3) {
            errorSpan.textContent = 'Username must be at least 3 characters';
            return false;
        } else {
            errorSpan.textContent = '';
            return true;
        }
    }

    function validatePassword() {
        const password = passwordInput.value;
        const errorSpan = document.getElementById('passwordError');
        
        if (password === '') {
            errorSpan.textContent = 'Password is required';
            return false;
        } else if (password.length < 4) {
            errorSpan.textContent = 'Password must be at least 4 characters';
            return false;
        } else {
            errorSpan.textContent = '';
            return true;
        }
    }

    // Form submission validation
    form.addEventListener('submit', function(e) {
        const isUsernameValid = validateUsername();
        const isPasswordValid = validatePassword();

        if (!isUsernameValid || !isPasswordValid) {
            e.preventDefault();
            showMessage('Please fix the errors above before submitting.', 'error');
        }
    });

    // Reset button functionality
    resetBtn.addEventListener('click', function() {
        form.reset();
        document.getElementById('usernameError').textContent = '';
        document.getElementById('passwordError').textContent = '';
        formMessage.style.display = 'none';
    });

    function showMessage(msg, type) {
        formMessage.textContent = msg;
        formMessage.className = 'form-message ' + type;
    }
});