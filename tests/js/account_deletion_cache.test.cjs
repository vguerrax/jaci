const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');

test('confirmed deletion erases only the affected partition', async () => {
    const owner = 'a'.repeat(64), other = 'b'.repeat(64);
    const data = new Map([
        ['jaci_pending_changes-'+owner, '1'], ['jaci_pending_changes-'+other, '1'],
        ['jaci-offline-active-owner', owner],
    ]);
    const deleted = [];
    const context = {window:{}, document:{querySelector:()=>null},
        localStorage:{getItem:k=>data.get(k),setItem:(k,v)=>data.set(k,v),removeItem:k=>data.delete(k)},
        indexedDB:{deleteDatabase(name) { deleted.push(name); const request = {}; queueMicrotask(()=>request.onsuccess()); return request; }},
        caches:{keys:async()=>['jaci-pages-v35-owner-'+owner, 'jaci-pages-v35-owner-'+other],delete:async key=>deleted.push(key)},
    };
    context.window.caches = context.caches;
    vm.runInNewContext(fs.readFileSync('app/static/js/account-deletion.js','utf8'),context);
    await context.window.JaciClearDeletedAccount(owner);
    assert.equal(data.has('jaci_pending_changes-'+owner), false);
    assert.equal(data.get('jaci_pending_changes-'+other), '1');
    assert.deepEqual(deleted,['jaci-offline-cache-'+owner,'jaci-pages-v35-owner-'+owner]);
    await context.window.JaciClearDeletedAccount('foreign');
    assert.equal(deleted.length,2);
});
