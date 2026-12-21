'use strict';
const assert=require('node:assert/strict');
const {parseRss,merge,collect,handler}=require('../netlify/functions/titulares.js');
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
    if(url.includes('ambito.com'))throw Error('offline');
    return {ok:true,text:async()=>xml};
  },now);
  assert.equal(partial.feedsOk,2);assert.equal(partial.items.length,1);
  assert.equal((await handler({httpMethod:'POST'})).statusCode,405);
  const failed=await collect(async()=>{throw Error('offline')},now);
  assert.equal(failed.feedsOk,0);assert.deepEqual(failed.items,[]);
  console.log('Titulares: RSS, fechas, enlaces, deduplicación y errores OK');
})().catch(e=>{console.error(e);process.exitCode=1});
