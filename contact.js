const form = document.querySelector('#contact-form');
const status = document.querySelector('#form-status');
const submit = form.querySelector('button[type="submit"]');
const label = submit.querySelector('span');
const apiUrl = import.meta.env.VITE_CONTACT_API_URL?.trim()
    || (import.meta.env.DEV ? 'http://localhost:5000' : '');

function showStatus(message, state) {
    status.textContent = message;
    status.dataset.state = state;
}

form.addEventListener('submit', async event => {
    event.preventDefault();
    if (submit.disabled || !form.reportValidity()) return;
    if (!apiUrl) {
        showStatus('The form is currently unavailable. Please try again later.', 'error');
        return;
    }

    const payload = Object.fromEntries(new FormData(form));
    submit.disabled = true;
    label.textContent = 'Sending…';
    showStatus('Sending your message…', 'pending');

    try {
        const response = await fetch(`${apiUrl.replace(/\/+$/, '')}/send-email`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload),
            signal: AbortSignal.timeout(25000),
        });
        const result = await response.json();
        if (!response.ok || result.success !== true) {
            showStatus(result.message || 'Could not send your message. Please try again.', 'error');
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
