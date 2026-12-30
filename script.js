const input = document.getElementById('endpointInput');
const output = document.getElementById('jsonOutput');
const fetchBtn = document.getElementById('fetchBtn');



async function loadEndpoint(path) {
    const cleanPath = path.replace(/^\/+/, '');
    input.value = cleanPath;
    output.textContent = 'Cargando...';

    try {
        const res = await fetch(cleanPath);
        if (!res.ok) throw new Error(`HTTP ${res.status} — No encontrado`);
        const data = await res.json();
        output.textContent = JSON.stringify(data, null, 2);
    } catch (err) {
        output.textContent = `Error: ${err.message}`;
    }
}

fetchBtn.addEventListener('click', () => loadEndpoint(input.value));

input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') loadEndpoint(input.value);
});

document.querySelectorAll('[data-path]').forEach((btn) => {
    btn.addEventListener('click', () => loadEndpoint(btn.dataset.path));
});