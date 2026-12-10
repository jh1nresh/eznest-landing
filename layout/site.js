// Progressive enhancement: readable stills remain the default without JavaScript.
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
if (downloads) {
  document.addEventListener('click', event => {
    const anchor = event.target.closest('a');
    if (anchor?.getAttribute('href') === '#download') {
      downloads.open = true;
      downloads.querySelector('summary').focus({ preventScroll: true });
    } else if (!downloads.contains(event.target) || anchor) {
      downloads.open = false;
    }
  });
  document.addEventListener('keydown', event => {
    if (event.key === 'Escape' && downloads.open) {
      downloads.open = false;
      downloads.querySelector('summary').focus();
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
