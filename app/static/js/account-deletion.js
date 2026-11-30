/* Limpa somente a partição confirmada como excluída pelo servidor. */
(function () {
    'use strict';
    async function clearDeletedAccount(owner) {
        if (!/^[a-f0-9]{64}$/.test(owner || '')) return;
        localStorage.setItem('jaci-deleted-account-' + owner, '1');
        for (const key of ['jaci_pending_changes', 'jaci_pending_errors', 'jaci_pending_conflicts']) {
            localStorage.removeItem(key + '-' + owner);
        }
        if (localStorage.getItem('jaci-offline-active-owner') === owner) {
            localStorage.removeItem('jaci-offline-active-owner');
        }
        await new Promise(resolve => {
            const request = indexedDB.deleteDatabase('jaci-offline-cache-' + owner);
            request.onsuccess = request.onblocked = request.onerror = resolve;
        });
        if ('caches' in window) {
            for (const key of await caches.keys()) {
                if (key.startsWith('jaci-pages-') && key.endsWith('-owner-' + owner)) await caches.delete(key);
            }
        }
    }
    window.JaciClearDeletedAccount = clearDeletedAccount;
    const owner = document.querySelector('meta[name="jaci-deleted-owner"]')?.content;
    if (owner) clearDeletedAccount(owner);
})();
