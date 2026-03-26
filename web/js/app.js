/* ══════════════════════════════════════════════
   Design Sojourn — Client JS
   ══════════════════════════════════════════════ */

/* ── HTMX event hooks ── */
document.body.addEventListener('htmx:afterSwap', function(evt) {
    // Re-run any dynamic init after HTMX swaps content
});

/* ── Sidebar active link highlight ── */
document.addEventListener('DOMContentLoaded', function() {
    const path = window.location.pathname;
    document.querySelectorAll('.sidebar-link').forEach(function(link) {
        const href = link.getAttribute('href');
        if (href === path || (href !== '/' && path.startsWith(href))) {
            link.classList.add('active');
        }
    });
});

/* ── Open folder in OS file manager ── */
window.openFolder = function(relativePath) {
    fetch('/open-folder?path=' + encodeURIComponent(relativePath))
        .then(function(r) { return r.json(); })
        .then(function(d) {
            if (d.ok && window.dsToast) {
                window.dsToast('Opened folder', 'success');
            } else if (d.error && window.dsToast) {
                window.dsToast(d.error, 'error');
            }
        })
        .catch(function() {
            if (window.dsToast) window.dsToast('Failed to open folder', 'error');
        });
};
