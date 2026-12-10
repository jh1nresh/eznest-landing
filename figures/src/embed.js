// Runs after the figure renders. Only layout information is sent to the parent;
// file:// previews have opaque origins and cannot use direct document access.
if (window.parent !== window && document.documentElement.classList.contains('embed')) {
  if (new URLSearchParams(location.search).get('presentation') === '1') {
    document.documentElement.classList.add('presentation');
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

