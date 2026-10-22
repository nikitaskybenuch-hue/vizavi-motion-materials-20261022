(()=>{const button=document.getElementById('menu-toggle'),links=document.getElementById('nav-links');
const close=()=>{button.setAttribute('aria-expanded','false');button.setAttribute('aria-label','Открыть меню');links.classList.remove('open');};
button.addEventListener('click',()=>{const open=button.getAttribute('aria-expanded')!=='true';button.setAttribute('aria-expanded',String(open));button.setAttribute('aria-label',open?'Закрыть меню':'Открыть меню');links.classList.toggle('open',open);});
links.querySelectorAll('a').forEach(a=>a.addEventListener('click',()=>{const id=a.getAttribute('href');const row=document.querySelector(id);if(row?.matches('[data-motion-step]')){const toggle=row.querySelector('.step-toggle');if(toggle.getAttribute('aria-expanded')!=='true')toggle.click();}close();}));
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&button.getAttribute('aria-expanded')==='true'){close();button.focus();}});
})();
