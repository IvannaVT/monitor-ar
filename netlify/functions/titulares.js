'use strict';
const FEEDS = [
  { source: 'Clarín', topic: 'Política', host: 'clarin.com', url: 'https://www.clarin.com/rss/politica/' },
  { source: 'Clarín', topic: 'Economía', host: 'clarin.com', url: 'https://www.clarin.com/rss/economia/' },
  { source: 'Ámbito', topic: 'Política', host: 'ambito.com', url: 'https://www.ambito.com/rss/pages/politica.xml' },
  { source: 'Ámbito', topic: 'Economía', host: 'ambito.com', url: 'https://www.ambito.com/rss/pages/economia.xml' },
  // Canal general oficial, únicamente política y economía (no mercados).
  { source: 'Ámbito', topic: 'Política/Economía', host: 'ambito.com', url: 'https://www.ambito.com/rss/pages/ultimas-noticias.xml', filterTopic: true },
  // Los editores ofrecen explícitamente estos canales para inclusión en sitios web:
  // https://www.letrap.com.ar/contenidos/rss.html
  // https://www.losandes.com.ar/contenidos/rss.html
  { source: 'Letra P', topic: 'Política', host: 'letrap.com.ar', url: 'https://www.letrap.com.ar/rss/pages/politica.xml' },
  { source: 'Letra P', topic: 'Economía', host: 'letrap.com.ar', url: 'https://www.letrap.com.ar/rss/pages/economia.xml' },
  { source: 'Los Andes', topic: 'Política', host: 'losandes.com.ar', url: 'https://www.losandes.com.ar/rss/pages/politica.xml' },
  { source: 'Los Andes', topic: 'Economía', host: 'losandes.com.ar', url: 'https://www.losandes.com.ar/rss/pages/economia.xml' },
  // Licencia para mostrar títulos y enlaces: https://perfil.com/paginas-estaticas/canales-rss-aRyGO0y2C3cJ
  { source: 'Perfil', topic: 'Política', host: 'perfil.com', url: 'https://www.perfil.com/feed/politica' },
  { source: 'Perfil', topic: 'Economía', host: 'perfil.com', url: 'https://www.perfil.com/feed/economia' },
  // Ofrece su RSS para otros sitios, sin copiar las notas: https://www.lapoliticaonline.com/institucionales/77763/
  { source: 'La Política Online', topic: 'Política', host: 'lapoliticaonline.com', url: 'https://www.lapoliticaonline.com/files/rss/politica.xml' },
  { source: 'La Política Online', topic: 'Economía', host: 'lapoliticaonline.com', url: 'https://www.lapoliticaonline.com/files/rss/economia.xml' }
];
// Diagnóstico técnico, sin redistribución. No habilitar en FEEDS sin acreditar las condiciones de uso.
const CANDIDATE_FEEDS = [
  { source: 'Infobae', topic: 'Política', host: 'infobae.com', url: 'https://www.infobae.com/arc/outboundfeeds/rss/category/politica/' },
  { source: 'Infobae', topic: 'Economía', host: 'infobae.com', url: 'https://www.infobae.com/arc/outboundfeeds/rss/category/economia/' },
  { source: 'La Nación', topic: 'Política', host: 'lanacion.com.ar', url: 'https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/politica/?outputType=xml' },
  { source: 'La Nación', topic: 'Economía', host: 'lanacion.com.ar', url: 'https://www.lanacion.com.ar/arc/outboundfeeds/rss/category/economia/?outputType=xml' },
  { source: 'La Nación', topic: 'Política/Economía', host: 'lanacion.com.ar', url: 'https://www.lanacion.com.ar/arc/outboundfeeds/rss/?outputType=xml', filterTopic: true },
  { source: 'elDiarioAR', topic: 'Política/Economía', host: 'eldiarioar.com', url: 'https://www.eldiarioar.com/rss/', filterTopic: true }
];
const MAX_AGE_MS = 72 * 60 * 60 * 1000;
function decodeXml(value) {
  const names = { amp: '&', lt: '<', gt: '>', quot: '"', apos: "'" };
  return value.replace(/&(#x[0-9a-f]+|#\d+|amp|lt|gt|quot|apos);/gi, (all, key) => {
    if (key[0] !== '#') return names[key.toLowerCase()] || all;
    const n = key[1].toLowerCase() === 'x' ? parseInt(key.slice(2),16) : Number(key.slice(1));
    return Number.isInteger(n) && n > 0 && n <= 0x10ffff && !(n >= 0xd800 && n <= 0xdfff) ? String.fromCodePoint(n) : all;
  });
}
function field(item, name) {
  const match = item.match(new RegExp('<'+name+'(?:\\s[^>]*)?>([\\s\\S]*?)<\\/'+name+'\\s*>','i'));
  if (!match) return '';
  return decodeXml(match[1].replace(/<!\[CDATA\[([\s\S]*?)\]\]>/g,'$1').trim()).trim();
}
function safeLink(value, host) {
  try {
    const u = new URL(value);
    if (u.protocol !== 'https:' || (u.hostname !== host && u.hostname !== 'www.'+host) || u.username || u.password || u.port) return '';
    return u.href;
  } catch { return ''; }
}
function parseRss(xml, feed, now = Date.now()) {
  if (typeof xml !== 'string' || !/<rss\b/i.test(xml) || !/<channel\b/i.test(xml)) throw new Error('RSS inválido');
  const rows = [];
  for(const match of xml.matchAll(/<item(?:\s[^>]*)?>([\s\S]*?)<\/item\s*>/gi)) {
    const body = match[1];
    const title = field(body,'title').replace(/\s+/g,' ').trim();
    const url = safeLink(field(body,'link'),feed.host);
    const rawDate = field(body,'pubDate');
    // Una fecha sin zona explícita no acredita el horario.
    if (!rawDate || !/(?:GMT|UTC|[+-]\d{4}|Z)\s*$/i.test(rawDate)) continue;
    const stamp = Date.parse(rawDate);
    if (!title || title.length > 400 || !url || !Number.isFinite(stamp) || stamp > now + 5*60000 || now-stamp > MAX_AGE_MS) continue;
    let topic=feed.topic;
    if(feed.filterTopic){
      const section=new URL(url).pathname.split('/')[1]?.toLowerCase();
      if(section!=='politica'&&section!=='economia')continue;
      topic=section==='politica'?'Política':'Economía';
    }
    rows.push({source:feed.source,topic,title,url,publishedAt:new Date(stamp).toISOString()});
  }
  return rows;
}
function merge(rows) {
  const urls=new Set(), titles=new Set(), count=new Map();
  const sorted=rows.slice().sort((a,b)=>b.publishedAt.localeCompare(a.publishedAt));
  const out=[];
  for(const item of sorted) {
    const u=new URL(item.url); u.hash='';
    for(const k of [...u.searchParams.keys()]) if (/^utm_/i.test(k)) u.searchParams.delete(k);
    const titleKey=item.title.normalize('NFKD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim();
    const urlKey=u.href;
    if(urls.has(urlKey)||titles.has(titleKey)||!titleKey)continue;
    const n=count.get(item.source)||0;
    if(n>=8)continue;
    urls.add(urlKey);titles.add(titleKey);count.set(item.source,n+1);out.push(item);
    if(out.length===16)break;
  }
  return out;
}
async function queryFeed(feed, fetchImpl, now) {
  try {
    const res=await fetchImpl(feed.url,{signal:AbortSignal.timeout(7000),headers:{Accept:'application/rss+xml, application/xml, text/xml'}});
    if(!res.ok)return {rows:[],status:'error',reason:'HTTP '+res.status};
    const xml=await res.text();
    if(xml.length>2_000_000)return {rows:[],status:'error',reason:'RSS demasiado grande'};
    let rows;
    try{rows=parseRss(xml,feed,now);}catch{return {rows:[],status:'error',reason:'RSS inválido'};}
    return {rows,status:rows.length?'ok':'empty'};
  } catch(e) {
    return {rows:[],status:'error',reason:e?.name==='TimeoutError'||e?.name==='AbortError'?'Tiempo agotado':'Error de conexión'};
  }
}
async function inspect(feeds, fetchImpl, now){
  const results=await Promise.all(feeds.map(feed=>queryFeed(feed,fetchImpl,now)));
  const channels=results.map((r,i)=>({source:feeds[i].source,topic:feeds[i].topic,url:feeds[i].url,status:r.status,recent:r.rows.length,...(r.reason?{reason:r.reason}:{})}));
  return {results,channels};
}
async function collect(fetchImpl=fetch, now=Date.now()) {
  const {results,channels}=await inspect(FEEDS,fetchImpl,now);
  const items=merge(results.flatMap(r=>r.rows));
  const ok=results.filter(r=>r.status!=='error').length;
  return { fetchedAt:new Date(now).toISOString(), feedsOk:ok, feedsTotal:FEEDS.length, items, channels };
}
async function diagnose(fetchImpl=fetch, now=Date.now()) {
  // Solo metadatos; nunca titulares, enlaces de artículos ni cuerpo de las notas de fuentes pendientes.
  const {channels}=await inspect([...FEEDS,...CANDIDATE_FEEDS],fetchImpl,now);
  return {fetchedAt:new Date(now).toISOString(),channels:channels.map((channel,i)=>({...channel,publication:i<FEEDS.length?'enabled':'pending'}))};
}
exports.parseRss=parseRss;
exports.merge=merge;
exports.collect=collect;
exports.diagnose=diagnose;
exports.handler=async function(event) {
  if(event.httpMethod!=='GET')return { statusCode:405,headers:{Allow:'GET'},body:'' };
  const payload=await collect();
  const ok=payload.feedsOk>0;
  return {
    statusCode:ok?200:503,
    headers:{
      'Content-Type':'application/json; charset=utf-8',
      'Cache-Control':ok?'public, max-age=300':'no-store',
      'Netlify-CDN-Cache-Control':ok?'public, s-maxage=900, stale-while-revalidate=1800, durable':'no-store',
      'X-Content-Type-Options':'nosniff'
    },
    body:JSON.stringify(payload)
  };
};