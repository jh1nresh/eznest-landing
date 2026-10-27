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

for (const frame of frames) {
  frame.addEventListener('load', () => {
    const doc = frame.contentDocument;
    if (motion.matches || !doc?.querySelector('#fig')) return;
    frame.closest('.live').nextElementSibling.hidden = true;
    // Size to the content, including wrapped controls and translated font metrics.
    const resize = () => {
      const bottom = Math.max(...[...doc.body.children].map(el =>
        el.getBoundingClientRect().bottom + frame.contentWindow.scrollY));
      frame.style.height = `${Math.ceil(bottom + 20)}px`;
    };
    frame._resizeObserver?.disconnect();
    frame._resizeObserver = new ResizeObserver(resize);
    frame._resizeObserver.observe(doc.body);
    doc.fonts.ready.then(resize);
    resize();
  });
}
motion.addEventListener('change', syncMotion);
syncMotion();

const menu = document.querySelector('.nav details');
menu.addEventListener('click', event => {
  if (event.target.closest('a')) menu.open = false;
});
document.addEventListener('keydown', event => {
  if (event.key === 'Escape' && menu.open) {
    menu.open = false;
    menu.querySelector('summary').focus();
  }
});
document.addEventListener('click', event => {
  if (!menu.contains(event.target)) menu.open = false;
});
