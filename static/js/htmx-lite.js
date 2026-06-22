/* HTMX-lite local adapter: supports hx-get/hx-post, hx-trigger load/input/click/submit, hx-target and innerHTML swap. */
(function () {
  const $ = (selector, root = document) => root.querySelector(selector);
  function serialize(el) {
    if (el.form) return new URLSearchParams(new FormData(el.form));
    if (el.tagName === 'FORM') return new URLSearchParams(new FormData(el));
    const params = new URLSearchParams();
    if (el.name) params.set(el.name, el.value || '');
    return params;
  }
  async function request(el) {
    const url = el.getAttribute('hx-get') || el.getAttribute('hx-post');
    const method = el.hasAttribute('hx-post') ? 'POST' : 'GET';
    if (!url) return;
    const target = $(el.getAttribute('hx-target') || '') || el;
    const params = serialize(el);
    const finalUrl = method === 'GET' && String(params).length ? `${url}${url.includes('?') ? '&' : '?'}${params}` : url;
    const options = { method, headers: { 'HX-Request': 'true' } };
    if (method === 'POST') { options.headers['Content-Type'] = 'application/x-www-form-urlencoded'; options.body = params; }
    const res = await fetch(finalUrl, options);
    const html = await res.text();
    if (el.getAttribute('hx-swap') !== 'none') target.innerHTML = html;
    document.dispatchEvent(new CustomEvent('htmx:afterSwap', { detail: { target, source: el } }));
  }
  function bind(el) {
    if (el.dataset.htmxLiteBound) return;
    el.dataset.htmxLiteBound = '1';
    const trigger = el.getAttribute('hx-trigger') || (el.tagName === 'FORM' ? 'submit' : 'click');
    if (trigger.includes('load')) request(el).catch(() => {});
    const eventName = trigger.includes('input') ? 'input' : trigger.includes('change') ? 'change' : trigger.includes('submit') ? 'submit' : 'click';
    let timer;
    el.addEventListener(eventName, (event) => {
      if (eventName === 'submit') event.preventDefault();
      clearTimeout(timer);
      const delay = /delay:(\d+)ms/.exec(trigger)?.[1];
      timer = setTimeout(() => request(el).catch(() => {}), Number(delay || 0));
    });
  }
  function scan(root = document) { root.querySelectorAll('[hx-get],[hx-post]').forEach(bind); }
  document.addEventListener('DOMContentLoaded', () => scan());
  document.addEventListener('htmx:afterSwap', (event) => scan(event.detail.target));
  window.htmx = { process: scan };
}());
