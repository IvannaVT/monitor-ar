'use strict';
const assert=require('node:assert/strict');
const {parseRss,merge,collect,diagnose,handler}=require('../netlify/functions/titulares.js');
const now=Date.parse('2026-12-21T18:00:00Z');
const feed={source:'Prueba',topic:'Política',host:'clarin.com'};
const item=(title,url,date)=>'<item><title><![CDATA['+title+']]></title><link>'+url+'</link><pubDate>'+date+'</pubDate></item>';
const good=item('Uno &amp; dos','https://www.clarin.com/politica/nota.html','Mon, 21 Dec 2026 14:00:00 -0300');
const xml='<rss version="2.0"><channel>'+good+
  item('Otra','javascript:alert(1)','Mon, 21 Dec 2026 14:00:00 -0300')+
  item('Futuro','https://clarin.com/futuro','Tue, 22 Dec 2026 14:00:00 -0300')+
  item('Vieja','https://clarin.com/vieja','Tue, 1 Dec 2026 14:00:00 -0300')+
  item('Sin zona','https://clarin.com/sin-zona','Mon, 21 Dec 2026 14:00:00')+
  item('Ajena','https://otro.com/nota','Mon, 21 Dec 2026 14:00:00 -0300')+'</channel></rss>';
(async ()=>{
  const rows=parseRss(xml,feed,now);
  assert.equal(rows.length,1);
  assert.equal(rows[0].title,'Uno & dos');
  assert.equal(rows[0].publishedAt,'2026-12-21T17:00:00.000Z');
  assert.throws(()=>parseRss('<html>error</html>',feed,now));
  assert.equal(merge([...rows,{...rows[0],url:rows[0].url+'?utm_source=test'}]).length,1);
  assert.equal(merge([...rows,{...rows[0],url:'https://clarin.com/otra',title:'UNO y dos'.replace('y','&')}]).length,1);
  const partial=await collect(async url=>{
    if(!url.includes('clarin.com'))throw Error('offline');
    return {ok:true,text:async()=>xml};
  },now);
  assert.equal(partial.feedsOk,2);assert.equal(partial.feedsTotal,13);assert.equal(partial.items.length,1);
  assert.equal(partial.channels.filter(c=>c.status==='error').length,11);
  const general={source:'Ámbito',topic:'Política/Economía',host:'ambito.com',filterTopic:true};
  const day='Mon, 21 Dec 2026 14:00:00 -0300';
  const generalXml='<rss><channel>'+item('Política','https://www.ambito.com/politica/nota-n1',day)+item('Economía','https://www.ambito.com/economia/nota-n2',day)+item('Mercados','https://www.ambito.com/finanzas/nota-n3',day)+'</channel></rss>';
  assert.deepEqual(parseRss(generalXml,general,now).map(r=>r.topic),['Política','Economía']);
  const calls=[];
  const simulated=async url=>{
    calls.push(url);
    if(url.includes('ambito.com/rss/pages/ultimas-noticias.xml')) return {ok:true,text:async()=>generalXml};
    if(url.includes('infobae.com'))return {ok:true,text:async()=>'<rss><channel>'+item('NO REDISTRIBUIR','https://www.infobae.com/politica/nota',day)+'</channel></rss>'};
    if(url.includes('letrap.com.ar'))return {ok:true,text:async()=>'<rss><channel>'+item('Nota Letra P','https://www.letrap.com.ar/politica/nota',day)+'</channel></rss>'};
    if(url.includes('losandes.com.ar'))return {ok:true,text:async()=>'<rss><channel>'+item('Nota Los Andes','https://www.losandes.com.ar/economia/nota',day)+'</channel></rss>'};
    if(url.includes('perfil.com'))return {ok:true,text:async()=>'<rss><channel>'+item('Nota Perfil','https://www.perfil.com/politica/nota',day)+'</channel></rss>'};
    if(url.includes('lapoliticaonline.com'))return {ok:true,text:async()=>'<rss><channel>'+item('Nota LPO','https://www.lapoliticaonline.com/economia/nota/',day)+'</channel></rss>'};
    if(url.includes('clarin.com'))return {ok:true,text:async()=>xml};
    return {ok:false,status:403};
  };
  const live=await collect(simulated,now);
  assert.equal(calls.length,13);
  assert.equal(live.items.length,7);
  assert.ok(live.items.some(r=>r.source==='Ámbito'));
  assert.ok(live.items.some(r=>r.source==='Letra P'));
  assert.ok(live.items.some(r=>r.source==='Los Andes'));
  assert.ok(live.items.some(r=>r.source==='Perfil'));
  assert.ok(live.items.some(r=>r.source==='La Política Online'));
  assert.ok(!calls.some(u=>u.includes('infobae.com')));
  const info=await diagnose(simulated,now);
  assert.equal(info.channels.length,19);
  assert.equal(info.channels.filter(c=>c.publication==='pending').length,6);
  assert.ok(info.channels.some(c=>c.source==='Infobae'&&c.status==='ok'));
  assert.ok(info.channels.some(c=>c.source==='La Nación'&&c.reason==='HTTP 403'));
  assert.ok(!JSON.stringify(info).includes('NO REDISTRIBUIR'));
  assert.ok(!JSON.stringify(info).includes('https://www.infobae.com/politica/nota'));
  assert.equal((await handler({httpMethod:'POST'})).statusCode,405);
  const failed=await collect(async()=>{throw Error('offline')},now);
  assert.equal(failed.feedsOk,0);assert.deepEqual(failed.items,[]);
  const html=require('node:fs').readFileSync('index.html','utf8');
  for(const host of ['letrap.com.ar','losandes.com.ar','perfil.com','lapoliticaonline.com'])assert(html.includes("'www."+host+"'"));
  console.log('Titulares: RSS, fechas, enlaces, deduplicación y errores OK');
})().catch(e=>{console.error(e);process.exitCode=1});
