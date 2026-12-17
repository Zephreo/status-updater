// ==UserScript==
// @name         Status Updater - Copy Roblox Cookie
// @namespace    status-updater
// @version      1.0.0
// @description  Copy your Roblox session cookie as a status-updater .env entry on demand.
// @match        https://www.roblox.com/*
// @grant        GM.cookie
// @grant        GM.setClipboard
// @grant        GM_registerMenuCommand
// @noframes
// @downloadURL  none
// ==/UserScript==

(() => {
    'use strict';

    GM_registerMenuCommand('Copy ROBLOX_COOKIE for .env', async () => {
        try {
            const cookies = await GM.cookie.list({
                url: 'https://www.roblox.com/',
                name: '.ROBLOSECURITY',
                partitionKey: {},
            });

            const values = new Set(cookies
                .filter(cookie => cookie.name === '.ROBLOSECURITY' && cookie.httpOnly
                    && cookie.secure && cookie.path === '/' && cookie.value)
                .map(cookie => cookie.value));

            if (!values.size) {
                alert('No Roblox session cookie was accessible. Sign in to Roblox and check Tampermonkey’s HttpOnly cookie permissions.');
                return;
            }
            if (values.size > 1) {
                alert('Multiple Roblox session cookies were found. Use a browser profile with a single Roblox login.');
                return;
            }

            const [cookie] = values;
            await GM.setClipboard(`ROBLOX_COOKIE=${cookie}`, 'text');
            alert('Copied the ROBLOX_COOKIE line. Replace that line in your local .env file.');
        } catch {
            alert('Could not copy the Roblox session cookie. Check Tampermonkey’s cookie permissions and try again.');
        }
    });
})();
