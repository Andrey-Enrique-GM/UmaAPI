const BASE_URL = 'https://andrey-enrique-gm.github.io/UmaAPI/';

const input = document.getElementById('endpointInput');
const output = document.getElementById('jsonOutput');
const fetchBtn = document.getElementById('fetchBtn');
const rawLink = document.getElementById('rawLink');
const statusBadge = document.getElementById('statusBadge');
const responseMeta = document.getElementById('responseMeta');
const copyUrlBtn = document.getElementById('copyUrlBtn');
const copyCodeBtn = document.getElementById('copyCodeBtn');
const codeExample = document.getElementById('codeExample');



async function loadEndpoint(path, scrollToTop = false) {
    const cleanPath = path.trim().replace(/^\/+/, '');
    input.value = cleanPath;
    rawLink.href = cleanPath;

    statusBadge.textContent = 'Consultando...';
    statusBadge.className = 'status-pill';
    responseMeta.textContent = '';
    output.textContent = 'Cargando...';

    if (scrollToTop) {
        input.scrollIntoView({ behavior: 'smooth', block: 'center' });
    }

    const start = performance.now();

    try {
        const res = await fetch(cleanPath);
        const ms = Math.round(performance.now() - start);

        if (!res.ok) {
            throw new Error(`HTTP ${res.status} — Endpoint no encontrado`);
        }

        const data = await res.json();
        const jsonText = JSON.stringify(data, null, 2);
        const kb = (new Blob([jsonText]).size / 1024).toFixed(1);

        statusBadge.textContent = `200 OK`;
        statusBadge.className = 'status-pill ok';
        responseMeta.textContent = `${ms} ms · ${kb} KB`;
        output.textContent = jsonText;
    } catch (err) {
        statusBadge.textContent = 'Error';
        statusBadge.className = 'status-pill err';
        responseMeta.textContent = err.message;
        output.textContent = `Error: ${err.message}`;
    }
}


async function copyText(text, button, defaultLabel) {
    try {
        await navigator.clipboard.writeText(text);
        button.textContent = '¡Copiado!';
        setTimeout(() => {
            button.textContent = defaultLabel;
        }, 1400);
    } catch {
        button.textContent = 'Error al copiar';
        setTimeout(() => {
            button.textContent = defaultLabel;
        }, 1400);
    }
}


fetchBtn.addEventListener('click', () => loadEndpoint(input.value));


input.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') loadEndpoint(input.value);
});


document.querySelectorAll('[data-path]').forEach((btn) => {
    btn.addEventListener('click', () => loadEndpoint(btn.dataset.path, true));
});


copyUrlBtn.addEventListener('click', () => {
    const cleanPath = input.value.trim().replace(/^\/+/, '');
    copyText(`${BASE_URL}${cleanPath}`, copyUrlBtn, 'Copiar URL');
});


copyCodeBtn.addEventListener('click', () => {
    copyText(codeExample.textContent, copyCodeBtn, 'Copiar código');
});



// Cargar Gentildonna automáticamente al abrir la página
loadEndpoint(input.value);
