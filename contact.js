const form = document.querySelector('#contact-form');
const status = document.querySelector('#form-status');
const submit = form.querySelector('button[type="submit"]');
const label = submit.querySelector('span');
const apiUrl = import.meta.env.VITE_FLASK_CONTACT_FORM_API_URL?.trim()
    || 'https://flask-contact-form-api.onrender.com';
const apiKey = import.meta.env.VITE_API_KEY?.trim();

function showStatus(message, state) {
    status.textContent = message;
    status.dataset.state = state;
}

form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled || !form.reportValidity()) return;
    if (!apiKey) {
        showStatus('The form is currently unavailable. Please try again later.', 'error');
        return;
    }

    const { name, email, message } = Object.fromEntries(new FormData(form));
    if (!name.trim() || !message.trim()) {
        showStatus('Enter your name and a message.', 'error');
        return;
    }
    submit.disabled = true;
    label.textContent = 'Sending…';
    showStatus('Sending your message…', 'pending');

    try {
        const response = await fetch(`${apiUrl.replace(/\/+$/, '')}/send-email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json', 'X-API-Key': apiKey },
            body: JSON.stringify({ name: name.trim(), email: email.trim(), message: message.trim() }),
            signal: AbortSignal.timeout(35000),
        });
        const result = await response.json();
        if (!response.ok || result.success !== true) {
            showStatus(result.message || 'Could not send your message. Please try again later.', 'error');
            return;
        }
        form.reset();
        showStatus('Thanks for reaching out. Your message was sent.', 'success');
    } catch {
        showStatus('Could not confirm delivery. Please try again later.', 'error');
    } finally {
        submit.disabled = false;
        label.textContent = 'Send message';
    }
});
