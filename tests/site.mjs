// Loopback only. Vary server data to catch session leakage and stale answers.
import {createServer} from 'node:http';
import {once} from 'node:events';
let stock = 0;
const shop = createServer((req, res) => {
  if (req.url !== '/stock') { res.writeHead(404); res.end(); return; }
  stock++;
  res.writeHead(stock === 2 ? 503 : 200, {'Content-Type': 'text/html'});
  res.end('<p id="stock">' + (stock === 1 ? 'Sold out' : 'Available') + '</p>');
});
shop.listen(0, '127.0.0.1');
await once(shop, 'listening');
const demo = {url: 'http://127.0.0.1:' + shop.address().port};
const server=createServer((req,res)=>{
  const u = new URL(req.url,'http://127.0.0.1');
  const body={
    '/redirect':()=>{res.statusCode=302;res.setHeader("Location","/static");return ''},
    '/failure':()=>{res.statusCode=503;return '<h1>Service unavailable</h1>'},
    '/csp':()=>{res.setHeader('Content-Security-Policy',"script-src 'none'");return '<h1>Safe</h1><script>document.querySelector("h1").textContent="Oops"</script>'},
    '/external':()=>'<h1>Loading</h1><script src="/set.js"></script>',
    '/set.js':()=>{res.setHeader("Content-Type","text/javascript");return 'document.querySelector("h1").textContent="Loaded"'},
    '/blocked':()=>`<h1>Loading</h1><script>fetch('`+demo.url+`/items')</script>`,
  }[u.pathname];
  if(!body){res.writeHead(404);res.end();return}
  res.setHeader('Cache-Control','no-store');
  res.setHeader('Content-Type','text/html; charset=utf-8');
  const html=body();
  res.end(u.pathname.endsWith('.js')?html:'<!doctype html><title>Agent test</title>'+html);
});
server.listen(0,'127.0.0.1');await once(server,'listening');
console.log(JSON.stringify({local:'http://127.0.0.1:'+server.address().port,shop:demo.url}));
