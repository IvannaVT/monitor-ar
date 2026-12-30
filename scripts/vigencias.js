/* Muestra al lector qué contenido quedó fuera de plazo, comparando con la fecha de hoy. */
(function(){
  'use strict';
  fetch('./data/vigencias.json',{cache:'no-store'}).then(r=>r.ok?r.json():[]).then(lista=>{
    const hoy=new Intl.DateTimeFormat('sv-SE',{timeZone:'America/Argentina/Buenos_Aires'}).format(new Date());
    const fuera=lista.filter(x=>x.vence<hoy),main=document.querySelector('.main-content');
    if(!fuera.length||!main)return;
    const box=document.createElement('details');box.className='det-txt';box.id='vigencias';
    const s=document.createElement('summary');s.textContent='Datos sin actualización reciente ('+fuera.length+')';
    const ul=document.createElement('ul');
    for(const x of fuera){const li=document.createElement('li');li.textContent=x.titulo+': último disponible '+x.ultimo;ul.append(li);}
    box.append(s,ul);main.prepend(box);
  }).catch(()=>{});
})();
