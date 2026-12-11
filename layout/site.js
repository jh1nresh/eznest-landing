// Progressive enhancement: readable stills remain the default without JavaScript.
// Aggregate only. Visitors never submit usage and get no tracking identifier.
async function refreshCommunityCount() {
  const box = document.querySelector('[data-community-count]');
  if (!box || document.hidden) return;
  try {
    const response = await fetch('/api/community-count', { credentials: 'omit', signal: AbortSignal.timeout(6000) });
    if (!response.ok) throw Error('Unavailable');
    const result = await response.json();
    if (!Number.isSafeInteger(result.completedNests) || result.completedNests < 0) throw Error('Invalid count');
    box.querySelector('[data-community-total]').textContent = result.completedNests.toLocaleString();
    box.hidden = false;
  } catch { box.hidden = true; }
}
refreshCommunityCount();
setInterval(refreshCommunityCount, 60000);
const motion = matchMedia('(prefers-reduced-motion: reduce)');
const frames = [...document.querySelectorAll('iframe[data-src]')];

function syncMotion() {
  for (const frame of frames) {
    const live = frame.closest('.live');
    const stills = live.nextElementSibling;
    if (motion.matches) {
      frame.removeAttribute('src');
      live.hidden = true;
      stills.hidden = false;
    } else {
      live.hidden = false;
      // Keep the fallback visible until the animation has loaded successfully.
      frame.src = frame.dataset.src;
    }
  }
}

// A local file preview cannot read an iframe's document. Let the loaded figure
// report readiness/height instead, accepting only messages from our own frames.
window.addEventListener('message', event => {
  const frame = frames.find(item => item.contentWindow === event.source);
  if (!frame?.hasAttribute('src') || motion.matches) return;
  const sourceURL = new URL(frame.src);
  const expectedOrigin = sourceURL.protocol === 'file:' ? 'null' : sourceURL.origin;
  if (event.origin !== expectedOrigin) return;
  const data = event.data;
  if (data?.type !== 'eznest:figure-layout' || !Number.isFinite(data.height)
      || data.height < 100 || data.height > 5000) return;
  frame.style.height = `${Math.ceil(data.height)}px`;
  frame.closest('.live').nextElementSibling.hidden = true;
});
motion.addEventListener('change', syncMotion);
syncMotion();

const downloads = document.querySelector('.download-picker');
const downloadDialog = document.getElementById('download-dialog');
if (downloads && downloadDialog && typeof downloadDialog.showModal === 'function') {
  const trigger = document.createElement('button');
  trigger.type = 'button';
  trigger.className = 'ez-btn download-trigger';
  trigger.innerHTML = downloads.querySelector('summary').innerHTML;
  trigger.setAttribute('aria-haspopup', 'dialog');
  downloads.before(trigger);
  downloadDialog.querySelector('[data-download-body]').append(downloads.querySelector('.download-options'));
  downloads.hidden = true;
  let opener = trigger;
  const openDownload = () => {
    if (downloadDialog.open) return;
    opener = document.activeElement;
    downloadDialog.showModal();
    document.documentElement.classList.add('modal-open');
  };
  trigger.addEventListener('click', openDownload);
  document.addEventListener('click', event => {
    if (event.target.closest('a')?.getAttribute('href') === '#download') {
      event.preventDefault();
      openDownload();
    }
  });
  downloadDialog.querySelector('.dialog-close').addEventListener('click', () => downloadDialog.close());
  downloadDialog.addEventListener('click', event => {
    const anchor = event.target.closest('a');
    if (anchor?.getAttribute('href')?.startsWith('#')) downloadDialog.close();
    if (event.target === downloadDialog) {
      const rect = downloadDialog.getBoundingClientRect();
      if (event.clientX < rect.left || event.clientX > rect.right || event.clientY < rect.top || event.clientY > rect.bottom) downloadDialog.close();
    }
  });
  downloadDialog.addEventListener('close', () => {
    document.documentElement.classList.remove('modal-open');
    if (opener?.isConnected) opener.focus({ preventScroll: true });
  });
  if (location.hash === '#download') openDownload();
  window.addEventListener('hashchange', () => {
    if (location.hash === '#download') openDownload();
  });
}

for (const copySetup of document.querySelectorAll('[data-copy-setup]')) {
  copySetup.hidden = false;
  copySetup.addEventListener('click', async () => {
    const status = document.getElementById(copySetup.dataset.status || 'copy-status');
    try {
      await navigator.clipboard.writeText(document.getElementById('setup-prompt').textContent.trim());
      status.textContent = 'Copied. Paste it into your AI assistant.';
    } catch {
      if (copySetup.closest('dialog')) {
        status.textContent = 'Copy wasn’t available. Select and copy the instructions below.';
        let fallback = copySetup.closest('dialog').querySelector('.copy-fallback');
        if (!fallback) {
          fallback = document.createElement('textarea');
          fallback.className = 'copy-fallback';
          fallback.readOnly = true;
          fallback.rows = 6;
          fallback.setAttribute('aria-label', 'Setup instructions');
          status.after(fallback);
        }
        fallback.value = document.getElementById('setup-prompt').textContent.trim();
        fallback.focus();
        fallback.select();
      } else {
        document.querySelector('.prompt-details').open = true;
        status.textContent = 'Select and copy the prompt below.';
      }
    }
  });
}

const menu = document.querySelector('.nav details');
if (menu) {
  menu.addEventListener('click', event => {
    if (event.target.closest('a')) menu.open = false;
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) {
      menu.open = false;
      menu.querySelector('summary')?.focus();
    }
  });
  document.addEventListener('click', event => {
    if (!menu.contains(event.target)) menu.open = false;
  });
}
