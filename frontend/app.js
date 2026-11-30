const $ = id => document.getElementById(id);
const names = {base:'Base original',cambio_precio:'Cambio de precio',duplicado:'Registro duplicado'};
const pretty = s => s.toLowerCase().replace(/\b\w/g,c=>c.toUpperCase());
const num = (n,d=0) => n === null ? '—' : Number(n).toLocaleString('es-EC',{minimumFractionDigits:d,maximumFractionDigits:d});
const money = n => n === null ? '—' : '$'+num(n,2);
const esc = s => String(s).replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
let data, controller, timer;
function selectCategory(category){$('category').value=category;load();}
function render(){
 const k=data.kpis, sim=data.simulation, rows=data.rows;
 $('updated').textContent='Carga: '+new Date(data.metadata.loaded_at).toLocaleString('es-EC')+' · Tasa: 19/11/2026';
 $('active').textContent=`${names[data.scenario]} · ${$('category').value || 'Todas las categorías'} · ${$('status').selectedOptions[0].text} · ≥ ${$('books').value} libros · Regla: ≤ ${money(data.maximum)} y ≥ ${num(data.minimum*100)}% · Consulta: ${new Date(data.queried_at).toLocaleTimeString('es-EC')}`;
 const cards=[['Categorías evaluadas',k.entities,'Dentro de los filtros'],['Cumplen la regla',k.selected,'Categorías priorizadas'],['Cumplimiento',k.compliance===null?'—':num(k.compliance,1)+'%','Seleccionadas / evaluadas'],['Precio medio por libro',money(k.mean_usd),'Ponderado por n.º de libros'],['Libros de 4–5 estrellas',k.high_pct===null?'—':num(k.high_pct,1)+'%','Sobre los libros visibles'],['Libros evaluados',k.books,'Sin duplicados']];
 $('kpis').innerHTML=cards.map(c=>`<article class="kpi"><div class="kpi-label">${c[0]}</div><strong>${c[1]}</strong><small>${c[2]}</small></article>`).join('');
 const first=rows.find(r=>r.selected);
 $('insight').innerHTML=`<b>↗</b><div><strong>${k.entities?`${k.selected} de ${k.entities} categorías cumplen el criterio de compra.`:'No hay categorías para esta selección.'}</strong><br>${first?`${esc(pretty(first.categoria))} tiene el menor precio entre las seleccionadas: ${money(first.promedio_usd)} por libro. Explora su detalle antes de decidir.`:'Ajusta los filtros o prueba otros umbrales en el simulador.'}</div>`;
 const empty='<div class="empty">Sin resultados para los filtros activos.</div>';
 const max=Math.max(60,...rows.map(r=>r.promedio_usd));
 $('bars').innerHTML=rows.length?rows.map(r=>`<div class="bar-row"><button class="bar-label" data-category="${esc(r.categoria)}">${esc(pretty(r.categoria))}</button><div class="track"><button aria-label="Explorar ${esc(r.categoria)}" data-category="${esc(r.categoria)}" class="fill ${r.selected?'':'no'}" style="width:${r.promedio_usd/max*100}%"></button></div><span class="bar-value">${num(r.promedio_usd,2)}</span></div>`).join(''):empty;
 $('composition').innerHTML=rows.length?rows.map(r=>`<div class="bar-row"><button class="bar-label" data-category="${esc(r.categoria)}">${esc(pretty(r.categoria))}</button><div class="composition-bar" title="${r.alta_valoracion} de ${r.libros} libros"><span style="width:${r.proporcion_alta*100}%"></span><span style="width:${100-r.proporcion_alta*100}%"></span></div><span class="bar-value">${num(r.proporcion_alta*100,1)}%</span></div>`).join(''):empty;
 const xmax=Math.max(65,data.maximum+5,...rows.map(r=>r.promedio_usd+5)), x=v=>45+v/xmax*375, y=v=>220-v*190;
 let svg=`<svg viewBox="0 0 450 270" role="img" aria-label="Dispersión del precio medio y proporción de alta valoración"><rect x="45" y="30" width="${x(data.maximum)-45}" height="${y(data.minimum)-30}" fill="#eff5df"/>`;
 for(let i=0;i<=4;i++){const v=i/4;svg+=`<line x1="45" x2="420" y1="${y(v)}" y2="${y(v)}" stroke="#e5e9df"/><text x="5" y="${y(v)+4}">${v*100}%</text><text x="${x(xmax*v)}" y="239" text-anchor="middle">${num(xmax*v)}</text>`;}
 svg+=`<line x1="${x(data.maximum)}" x2="${x(data.maximum)}" y1="30" y2="220" stroke="#71995f" stroke-dasharray="4"/><line x1="45" x2="420" y1="${y(data.minimum)}" y2="${y(data.minimum)}" stroke="#71995f" stroke-dasharray="4"/><text x="220" y="260" text-anchor="middle">Precio medio (USD)</text><text x="45" y="16">Proporción de libros con 4–5 estrellas</text>`;
 rows.forEach(r=>{svg+=`<circle tabindex="0" role="button" aria-label="${esc(r.categoria)}: ${money(r.promedio_usd)}, ${num(r.proporcion_alta*100,1)}%" data-category="${esc(r.categoria)}" cx="${x(r.promedio_usd)}" cy="${y(r.proporcion_alta)}" r="7" fill="${r.selected?'#267c62':'#b87950'}" stroke="white" stroke-width="2"><title>${esc(pretty(r.categoria))}: ${money(r.promedio_usd)} · ${num(r.proporcion_alta*100,1)}%</title></circle>`;});
 $('scatter').innerHTML=rows.length?svg+'</svg>':empty;
 $('simulation').innerHTML=`<span>SELECCIÓN ORIGINAL<strong>${sim.original}</strong></span><span>SELECCIÓN SIMULADA<strong>${sim.selected}</strong></span><span>CAMBIO NETO<strong>${sim.delta>0?'+':''}${sim.delta}</strong></span>`;
 $('comparison-cards').innerHTML=Object.entries(names).map(([s,n])=>{const a=data.comparison.filter(r=>r.escenario===s);return `<div class="compare-card">${n}<p><strong>${a.filter(r=>r.selected).length}</strong> / ${a.length} seleccionadas</p></div>`;}).join('');
 $('comparison').innerHTML='<div class="comparison-chart">'+Object.entries(names).map(([s,n])=>{const a=data.comparison.filter(r=>r.escenario===s);return `<div class="bar-row"><span>${n}</span><div class="track"><span class="fill" style="width:${a.length?a.filter(r=>r.selected).length/a.length*100:0}%"></span></div><span>${a.length?num(a.filter(r=>r.selected).length/a.length*100,1)+'%':'—'}</span></div>`;}).join('')+'</div>';
 const affected=data.comparison.filter(r=>r.escenario!=='base'&&(r.change!=='Se conserva'||Math.abs(r.delta_usd)>1e-9));
 $('changes').innerHTML=affected.length?affected.map(r=>`<tr><td>${names[r.escenario]} / ${esc(pretty(r.categoria))}</td><td>${money(r.base_usd)}</td><td>${money(r.promedio_usd)}</td><td>${r.delta_usd>0?'+':''}${money(r.delta_usd)}</td><td>${r.base_rank||'—'} → ${r.rank||'—'}</td><td>${r.change}</td></tr>`).join(''):'<tr><td colspan="6">No hay cambios frente a la base en la población filtrada.</td></tr>';
 const dup=data.comparison.filter(r=>r.escenario==='duplicado');
 $('duplicate').textContent=`Conservación: ${dup.filter(r=>r.change==='Se conserva'&&Math.abs(r.delta_usd)<1e-9).length} de ${dup.length} categorías mantienen precio, decisión y prioridad. Auditoría del ETL completo: 175 registros leídos − 1 duplicado = 174 libros únicos.`;
 $('rows').innerHTML=rows.length?rows.map(r=>`<tr><td><button class="link" data-detail="${esc(r.categoria)}">${esc(pretty(r.categoria))}</button></td><td>${r.libros}</td><td>${money(r.promedio_usd)}</td><td>${num(r.proporcion_alta*100,1)}% (${r.alta_valoracion})</td><td>${r.rank||'—'}</td><td><span class="badge ${r.selected?'':'no'}">${r.selected?'Seleccionada':'No seleccionada'}</span></td><td>${r.event}</td></tr>`).join(''):'<tr><td colspan="7" class="empty">Sin resultados. Restablece los filtros para volver al catálogo.</td></tr>';
 $('entity').hidden=true;
 document.querySelectorAll('[data-category]').forEach(el=>{el.onclick=()=>selectCategory(el.dataset.category);el.onkeydown=e=>{if(e.key==='Enter')selectCategory(el.dataset.category);};});
 document.querySelectorAll('[data-detail]').forEach(el=>el.onclick=()=>detail(el.dataset.detail));
}
function detail(category){const r=data.rows.find(r=>r.categoria===category);$('entity').hidden=false;$('entity').innerHTML=`<button class="secondary" id="close-detail">Cerrar detalle</button><strong>${esc(pretty(r.categoria))} · ${names[data.scenario]}</strong><br>${r.libros} libros únicos; ${r.alta_valoracion} con 4 o 5 estrellas.<br>Precio: ${money(r.promedio_gbp)} GBP × ${num(r.tasa,4)} USD/GBP = ${money(r.promedio_usd)} USD.<br>Evaluación de precio: ${money(r.promedio_usd)} ≤ ${money(data.maximum)}: <b>${r.promedio_usd<=data.maximum?'cumple':'no cumple'}</b>.<br>Evaluación de valoración: ${num(r.proporcion_alta*100,2)}% ≥ ${num(data.minimum*100)}%: <b>${r.proporcion_alta>=data.minimum?'cumple':'no cumple'}</b>.<br>Decisión original: ${r.original?'seleccionada':'no seleccionada'}. Decisión simulada: ${r.selected?'seleccionada':'no seleccionada'}.<p class="help">El detalle llega a la categoría: el extracto integrado no contiene filas individuales de libros.</p>`;$('close-detail').onclick=()=>{$('entity').hidden=true;};$('entity').scrollIntoView({behavior:'smooth',block:'nearest'});}
async function load(){
 if(controller)controller.abort();controller=new AbortController();const current=controller;
 $('state').className='loading';$('state').textContent='Consultando PostgreSQL…';$('content').style.opacity='.45';$('export').disabled=true;
 $('max-value').textContent=money(Number($('maximum').value));$('min-value').textContent=$('minimum').value+'%';
 const params=new URLSearchParams(Object.fromEntries(['scenario','category','status','books','maximum','minimum'].map(id=>[id,$(id).value])));
 try{const response=await fetch('/api/dashboard?'+params,{signal:current.signal,cache:'no-store'});const result=await response.json();if(!response.ok)throw Error(result.error);data=result;if($('category').options.length===1){data.categories.forEach(c=>$('category').add(new Option(pretty(c),c)));}render();$('content').hidden=false;$('state').textContent='';$('state').className='';$('export').disabled=false;}
 catch(e){if(e.name==='AbortError')return;$('content').hidden=true;$('state').className='error';$('state').textContent=e.message+' Usa Actualizar datos para reintentar.';}
 finally{if(current===controller)$('content').style.opacity='1';}
}
['scenario','category','status','books'].forEach(id=>$(id).addEventListener('change',load));
['maximum','minimum'].forEach(id=>$(id).addEventListener('input',()=>{clearTimeout(timer);$('max-value').textContent=money(Number($('maximum').value));$('min-value').textContent=$('minimum').value+'%';timer=setTimeout(load,160);}));
$('refresh').onclick=load;
$('restore').onclick=()=>{$('maximum').value=50;$('minimum').value=35;load();};
$('reset').onclick=()=>{$('scenario').value='base';$('category').value='';$('status').value='';$('books').value=0;$('maximum').value=50;$('minimum').value=35;load();};
$('export').onclick=()=>{if(!data)return;const columns=['escenario','categoria','libros','promedio_usd','proporcion_alta','rank','selected','event'];const csv=[columns.join(';'),...data.rows.map(r=>columns.map(c=>'"'+String(r[c]??'').replaceAll('"','""')+'"').join(';'))].join('\r\n');const a=document.createElement('a');a.href=URL.createObjectURL(new Blob(['\uFEFF'+csv],{type:'text/csv;charset=utf-8'}));a.download='libris-'+data.scenario+'.csv';a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000);};
load();
