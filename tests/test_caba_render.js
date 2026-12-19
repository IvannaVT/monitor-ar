const fs=require('fs'),path=require('path'),assert=require('assert'),vm=require('vm');
const root=path.join(__dirname,'..');
const CABA=JSON.parse(fs.readFileSync(path.join(root,'data/caba_data.json'),'utf8'));
const html=fs.readFileSync(path.join(root,'index.html'),'utf8');
const a=html.indexOf('async function renderCaba(){'),b=html.indexOf('\nfunction renderTablaVar()',a);
assert(a>=0&&b>a);
const nodes=new Map();
const document={
 getElementById(id){if(!nodes.has(id))nodes.set(id,{innerHTML:'',setAttribute(){},addEventListener(){},focus(){},scrollIntoView(){}});return nodes.get(id);},
 querySelectorAll(){return []}
};
const esc=v=>String(v).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const months=['Jul-26','Ago-26','Sep-26','Oct-26','Nov-26','Dic-26'];
const context={CABA,document,esc,MIPC:months,MESI:months,IPCBA_FULL:[1,2,3,4,5,null],ICC_CABA_13:[10,20,30,40,50,null]};
(async()=>{
 await vm.runInNewContext(html.slice(a,b)+'\nrenderCaba()',context);
 const h=nodes.get('cabaCont').innerHTML;
 for(const s of ['Survei Consultores','Escenario 1 · candidatos individuales','Escenario 2 · espacios políticos','29,5%','35,4%','24,2%','universo, técnica y margen no informados','Explanans · CABA, apertura de la encuesta nacional','Jefatura de Gobierno 2027 · DC Consultores','Política y elecciones'].slice(0,-1))assert(h.includes(s),s);
 assert(h.includes('Filas N2: 2854, 2855, 2856, 2857, 2858, 2859, 2860, 2861, 2862, 2863'));
 assert(h.includes('Filas N2: 2864, 2865, 2866, 2867, 2868, 2869, 2870'));
 assert(h.includes(CABA.survei_nov.url));
 assert(!h.includes('undefined'));
 console.log('Render aislado CABA: OK');
})().catch(e=>{console.error(e);process.exitCode=1});
