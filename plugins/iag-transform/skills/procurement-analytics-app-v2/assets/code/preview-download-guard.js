/* preview-download-guard.js (v3p): load it in the first <script> of the body, before any code that downloads.
   It does nothing when the page is opened on its own (file:// or its own tab). */
/* ---- Downloads inside a preview frame  ----
   SharePoint (and Teams, Outlook…) can show an HTML file inside a sandboxed preview frame. Scripts run there, but the
   browser blocks every download silently (no error, no file) unless the frame allows them. So when this page is inside
   another page, every download attempt (Export model, PowerPoint, saving the HTML) also explains what to do. */
const IN_PREVIEW_FRAME = (() => { try { return window.self !== window.top; } catch (e) { return true; } })()
  || (location.protocol !== 'file:' && window.origin === 'null');
function previewDownloadNotice(name) {
  if (!IN_PREVIEW_FRAME) return;
  const show = () => {
    let d = document.getElementById('dlBlockedBar');
    if (!d) {
      d = document.createElement('div'); d.id = 'dlBlockedBar'; d.setAttribute('role', 'alert');
      d.style.cssText = 'position:fixed;left:8px;right:8px;bottom:8px;z-index:5001;max-width:620px;margin:0 auto;padding:12px 16px;border-radius:14px;background:#233038;color:#fff;font:500 13px/1.45 Inter,system-ui,sans-serif;box-shadow:0 10px 30px rgba(29,29,27,.35);display:flex;gap:12px;align-items:flex-start';
      d.innerHTML = '<div><strong style="font-weight:700">The file may not have been saved.</strong> This tool is open inside a preview (for example SharePoint or Teams), and previews usually block downloads. '
        + 'To export: download the HTML from SharePoint (select the file › Download) or open it from a synced folder on your computer, and use the tool from there.<div class="dlb-name" style="opacity:.75;margin-top:4px"></div></div>';
      const x = document.createElement('button'); x.textContent = '×'; x.setAttribute('aria-label', 'Close');
      x.style.cssText = 'border:0;background:none;color:#fff;font-size:20px;line-height:1;cursor:pointer;padding:0 2px'; x.onclick = () => d.remove();
      d.appendChild(x); document.body.appendChild(d);
    }
    d.querySelector('.dlb-name').textContent = name ? 'File: ' + name : '';
  };
  if (document.body) show(); else document.addEventListener('DOMContentLoaded', show);
}
if (IN_PREVIEW_FRAME) {
  const nativeClick = HTMLAnchorElement.prototype.click;
  HTMLAnchorElement.prototype.click = function () { if (this.hasAttribute('download')) previewDownloadNotice(this.getAttribute('download')); return nativeClick.call(this); };
  document.addEventListener('click', (e) => { const a = e.target && e.target.closest && e.target.closest('a[download]'); if (a && e.isTrusted) previewDownloadNotice(a.getAttribute('download')); }, true);
}
