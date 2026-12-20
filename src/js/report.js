(() => {
  if (window !== top) {
    document.documentElement.classList.add('em');
    addEventListener('keydown', (e) => {
      if (e.key === 'Escape') parent.postMessage('close', '*');
    });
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
