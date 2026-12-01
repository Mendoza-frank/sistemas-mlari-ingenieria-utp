(() => {
  'use strict';
  const root = document.getElementById('mlari-assistant');
  if (!root) return;
  root.innerHTML = '<button class="mlari-ai-toggle" type="button" aria-expanded="false"><span>Asistente MLARI</span><small>Ayuda experta</small></button><section class="mlari-ai-panel" hidden><header><div><strong>Asistente MLARI</strong><small>Diagnóstico, recomendaciones y guía de solución</small></div><button class="mlari-ai-close" type="button" aria-label="Cerrar">×</button></header><div class="mlari-ai-history" role="log" aria-live="polite"><div class="mlari-ai-welcome"><b>¿En qué puedo ayudarte?</b><p>Consulta alertas y mediciones, pide orientación para resolver incidencias o encuentra la pantalla adecuada. Recibirás recomendaciones basadas en los datos disponibles.</p></div></div><div class="mlari-ai-form"><label for="mlari-ai-input">Escribe tu consulta</label><div><input id="mlari-ai-input" maxlength="1000" autocomplete="off" placeholder="Por ejemplo: ayúdame a revisar las alertas de red"><button type="button">Enviar</button></div><small>Puedo guiarte y enlazar a las funciones de MLARI. Los cambios de red requieren autorización.</small></div></section>';
  const toggle = root.querySelector('.mlari-ai-toggle');
  const panel = root.querySelector('.mlari-ai-panel');
  const history = root.querySelector('.mlari-ai-history');
  const form = root.querySelector('.mlari-ai-form');
  const input = root.querySelector('input');
  const submit = form.querySelector('button');
  let unread = 0, completedRequests = 0;
  const setOpen = open => { panel.hidden = !open; toggle.setAttribute('aria-expanded', String(open)); if (open) { unread = 0; toggle.classList.remove('has-unread'); const badge=toggle.querySelector('.mlari-ai-unread'); if(badge)badge.remove(); input.focus(); } };
  toggle.addEventListener('click', () => setOpen(panel.hidden));
  root.querySelector('.mlari-ai-close').addEventListener('click', () => setOpen(false));
  const add = (role, text, indicator='') => {
    if (role === 'system' && text === '__LOADING__') {
      const box = document.createElement('div'); box.className = 'mlari-ai-loading'; box.setAttribute('role','status');
      box.innerHTML = '<span class="mlari-ai-spinner" aria-hidden="true"></span><span class="mlari-ai-loading-copy"><b>Analizando tu consulta</b><small>Conectando con MLARI y preparando una respuesta con los datos disponibles…</small><i class="mlari-ai-dots"><u></u><u></u><u></u></i></span>';
      history.append(box); history.scrollTop = history.scrollHeight; return box;
    }
    const p = document.createElement('p'); p.className = 'mlari-ai-message ' + role;
    if(role==='assistant'&&indicator){const icon=document.createElement('span');icon.className='mlari-ai-state-icon';icon.textContent=indicator+' ';p.append(icon);}
    const pattern = /\[([^\]\n]{1,90})\]\(((?:https?:\/\/[^\/\s)]+)?\/cacti\/(?:graph\.php\?action=view&local_graph_id=\d+|plugins\/mlari\/(?:index|elementos|monitoreo|calidad|modelo|predicciones|alertas|episodios|episodio|acciones|intervenciones|atencion|incidentes|auditoria|laboratorio|configuracion|exportacion|asistente)\.php(?:\?[\w=&]*)?|(?:user_admin|user_group_admin|host|graphs|graph_view|reports_admin|settings|utilities|sites|pollers|about)\.php))\)/g;
    if (role === 'assistant') {
      let start = 0, match;
      while ((match = pattern.exec(text)) !== null) {
        p.append(document.createTextNode(text.slice(start, match.index)));
        const a = document.createElement('a'); a.href = match[2]; a.textContent = match[1]; a.rel = 'noopener'; p.append(a);
        start = pattern.lastIndex;
      }
      p.append(document.createTextNode(text.slice(start)));
    } else p.textContent = text;
    history.append(p); history.scrollTop = history.scrollHeight; return p;
  };
  fetch(root.dataset.api,{method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded;charset=UTF-8'},body:new URLSearchParams({action:'history',__csrf_magic:root.dataset.csrf})})
    .then(r=>r.ok?r.json():null).then(data=>{for(const turn of data?.history||[]) add(turn.role==='user'?'user':'assistant',turn.text||'');}).catch(()=>{});
  const send = async () => {
    const message = input.value.trim();
    if (!message || submit.disabled) return;
    add('user', message); input.value = ''; submit.disabled = true;
    const pending = add('system', '__LOADING__');
    try {
      const body = new URLSearchParams({message,__csrf_magic:root.dataset.csrf});
      const response = await fetch(root.dataset.api, {method:'POST',credentials:'same-origin',headers:{'Content-Type':'application/x-www-form-urlencoded;charset=UTF-8'},body});
      const data = await response.json();
      pending.remove();
      if (!response.ok || data.error) add('system', data.error || 'No se pudo completar la consulta.');
      else {
        const answer=String(data.answer || '').replace(/\*{1,3}([^*]+)\*{1,3}/g, '$1').replace(/^\s*[-•]\s+/gm, '').replace(/^\s*#{1,6}\s+/gm, '').replace(/\n{3,}/g, '\n\n').trim();
        const delay=completedRequests===0?0:5000;
        if(delay) { pending.classList.add('mlari-ai-loading-delayed'); pending.querySelector('b').textContent='Respuesta preparada'; pending.querySelector('small').textContent='Organizando la información para presentarla con claridad…'; await new Promise(resolve=>setTimeout(resolve,delay)); }
        pending.remove(); add('assistant', answer, estadoEmoji(answer)); completedRequests++;
        if(panel.hidden) markUnread();
        playDoneSound(panel.hidden);
      }
    } catch { pending.remove(); add('system', 'No se pudo conectar con el asistente. Comprueba la conexión e inténtalo nuevamente.'); }
    finally { submit.disabled = false; input.focus(); }
  };
  function estadoEmoji(answer) {
    if (/\b(cr[ií]tico|ca[ií]do|sin respuesta|falla|fallo|p[eé]rdida|alerta|degradaci[oó]n)\b/i.test(answer)) return '⚠️';
    if (/\b(operativo|estable|normal|correctamente|sin alertas)\b/i.test(answer)) return '✅';
    return 'ℹ️';
  }
  function markUnread() {
    unread++; toggle.classList.add('has-unread');
    let badge=toggle.querySelector('.mlari-ai-unread');
    if(!badge){badge=document.createElement('b');badge.className='mlari-ai-unread';badge.setAttribute('aria-label','Respuesta sin leer');toggle.append(badge);}
    badge.textContent=unread>9?'9+':String(unread);
  }
  function playDoneSound(loud=false) {
    try {
      const AudioContext = window.AudioContext || window.webkitAudioContext;
      if (!AudioContext) return;
      const ctx = new AudioContext(), now = ctx.currentTime;
      [[loud?740:660,0],[loud?990:880,.16],[loud?880:660,.34]].forEach(([freq,offset])=>{const osc=ctx.createOscillator(),gain=ctx.createGain();osc.frequency.value=freq;osc.type='sine';gain.gain.setValueAtTime(.0001,now+offset);gain.gain.exponentialRampToValueAtTime(loud?.22:.07,now+offset+.02);gain.gain.exponentialRampToValueAtTime(.0001,now+offset+.2);osc.connect(gain);gain.connect(ctx.destination);osc.start(now+offset);osc.stop(now+offset+.21);});
      setTimeout(()=>ctx.close(),400);
    } catch (_) {}
  }
  submit.addEventListener('click', send);
  input.addEventListener('keydown', event => { if (event.key === 'Enter') { event.preventDefault(); send(); } });
})();
