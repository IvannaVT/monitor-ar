'use strict';
const {diagnose}=require('./titulares.js');
// Consulta manual de salud RSS. No se llama desde la portada ni redistribuye titulares.
exports.handler=async function(event) {
  if(event.httpMethod!=='GET')return {statusCode:405,headers:{Allow:'GET'},body:''};
  return {
    statusCode:200,
    headers:{
      'Content-Type':'application/json; charset=utf-8',
      'Cache-Control':'public, max-age=300',
      'Netlify-CDN-Cache-Control':'public, s-maxage=900',
      'X-Content-Type-Options':'nosniff'
    },
    body:JSON.stringify(await diagnose())
  };
};
