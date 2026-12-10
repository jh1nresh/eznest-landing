// Runs after the figure renders. Only layout information is sent to the parent;
// file:// previews have opaque origins and cannot use direct document access.
if (window.parent !== window && document.documentElement.classList.contains('embed')) {
  if (new URLSearchParams(location.search).get('presentation') === '1') {
    document.documentElement.classList.add('presentation');
    // Continuous hero playback remains keyboard-pausable without a toolbar.
    if (typeof ezSt !== 'undefined') {
      const pause = document.createElement('button');
      pause.className = 'motion-control';
      pause.type = 'button';
      pause.textContent = 'Pause animation';
      pause.setAttribute('aria-pressed', 'false');
      pause.addEventListener('click', () => {
        if (ezSt.auto || ezSt.running) { ezStop(); ezRefresh(); pause.textContent = 'Play animation'; pause.setAttribute('aria-pressed', 'true'); }
        else { ezAutoplay(); pause.textContent = 'Pause animation'; pause.setAttribute('aria-pressed', 'false'); }
      });
      document.body.append(pause);
    }
  }
  const targetOrigin = location.protocol === 'file:' ? '*' : location.origin;
  const reportLayout = () => {
    const bottom = Math.max(...[...document.body.children].map(element =>
      element.getBoundingClientRect().bottom + window.scrollY));
    window.parent.postMessage({
      type: 'eznest:figure-layout',
      height: Math.ceil(bottom + 12),
    }, targetOrigin);
  };
  new ResizeObserver(reportLayout).observe(document.body);
  document.fonts.ready.then(reportLayout);
  window.addEventListener('load', reportLayout);
  reportLayout();
}

