(() => {
  if (window !== top) {
    document.documentElement.classList.add('em');
    addEventListener('keydown', (e) => {
      if (e.key === 'Escape') parent.postMessage('close', '*');
    });

    const postHeight = () => {
      const h = Math.max(
        document.body ? document.body.scrollHeight : 0,
        document.documentElement.scrollHeight
      );
      if (h > 100) {
        parent.postMessage({ type: 'reportHeight', height: h + 32 }, '*');
      }
    };

    if ('ResizeObserver' in window) {
      const ro = new ResizeObserver(postHeight);
      if (document.body) ro.observe(document.body);
    }
    addEventListener('load', postHeight);
    setTimeout(postHeight, 120);
    setTimeout(postHeight, 450);
  }

  const toggle = document.getElementById('tm');
  if (toggle) {
    toggle.onclick = () => {
      const d = document.documentElement;
      d.dataset.theme = d.dataset.theme === 'light' ? 'dark' : 'light';
      try {
        localStorage.theme = d.dataset.theme;
      } catch (e) {}
    };
  }
})();
