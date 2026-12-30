/* Vigencias del respaldo publicado y del período fiscal efectivamente validado en el navegador. */
(function(root){
  'use strict';
  const meses=['ene','feb','mar','abr','may','jun','jul','ago','sep','oct','nov','dic'];
  const fechaValida=s=>typeof s==='string'&&/^\d{4}-\d{2}-01$/.test(s)&&Number(s.slice(5,7))>=1&&Number(s.slice(5,7))<=12;
  function ajustarFiscal(lista,periodo){
    if(!fechaValida(periodo))return lista;
    return lista.map(x=>{
      if(x.id!=='fiscal'||!fechaValida(x.periodo)||periodo<=x.periodo||!x.plazo)return x;
      const a=Number(periodo.slice(0,4)),m=Number(periodo.slice(5,7));
      const {meses_desde_ultimo,dia}=x.plazo;
      if(!Number.isInteger(meses_desde_ultimo)||meses_desde_ultimo<0||!Number.isInteger(dia)||dia<1||dia>28)return x;
      const vence=new Date(Date.UTC(a,m-1+meses_desde_ultimo,dia)).toISOString().slice(0,10);
      return {...x,periodo,ultimo:meses[m-1]+'-'+periodo.slice(2,4),vence};
    });
  }
  function vencidos(lista,hoy){return lista.filter(x=>x.vence<hoy);}
  if(typeof module!=='undefined'&&module.exports){module.exports={ajustarFiscal,vencidos};return;}
  let base=null;
  function render(){
    if(!Array.isArray(base))return;
    const paso=base.find(x=>x.id==='paso');
    const estado=document.getElementById('pasoEstadoCorte');
    if(estado&&paso?.texto_publico)estado.textContent=paso.texto_publico;
    // Solo se concilia el resultado fiscal: el ICG histórico por API no sustituye el ICG del radar.
    const lista=ajustarFiscal(base,root.IndicadoresAPI?.periodoFiscal?.());
    const hoy=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Argentina/Buenos_Aires'}).format(new Date());
    const fuera=vencidos(lista,hoy),main=document.querySelector('.main-content');
    let box=document.getElementById('vigencias');
    if(!fuera.length){if(box)box.remove();return;}
    if(!main)return;
    if(!box){box=document.createElement('details');box.className='det-txt';box.id='vigencias';main.prepend(box);}
    const s=document.createElement('summary');s.textContent='Datos sin actualización reciente ('+fuera.length+')';
    const ul=document.createElement('ul');
    for(const x of fuera){const li=document.createElement('li');li.textContent=x.titulo+': último disponible '+x.ultimo;ul.append(li);}
    box.replaceChildren(s,ul);
  }
  root.addEventListener('monitor-ar:fiscal-periodo',render);
  fetch('./data/vigencias.json',{cache:'no-store'}).then(r=>r.ok?r.json():[]).then(lista=>{base=lista;render();}).catch(()=>{});
})(typeof window!=='undefined'?window:globalThis);
