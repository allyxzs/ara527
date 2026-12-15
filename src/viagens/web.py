"""Interface web do ARA 527: um passaporte aberto, com carimbos e bilhete.

Página única inline, sem CDN/fonte externa. Os carimbos vêm da análise da
demo (API local); o formulário monta um roteiro e chama POST /api/analisar.
"""

HTML = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<title>ARA 527 — Viagens</title>
<style>
 body{margin:0;background:#2b2d42;font-family:Georgia,'Times New Roman',serif;color:#222}
 .mesa{max-width:1060px;margin:28px auto;padding:0 16px}
 .passaporte{display:flex;box-shadow:0 24px 60px rgba(0,0,0,.55);border-radius:10px;overflow:hidden}
 .capa{background:linear-gradient(160deg,#14213d,#1d3557 60%,#14213d);color:#e8c872;width:300px;
   padding:34px 26px;text-align:center;border-right:6px solid #0d1526}
 .capa .brasao{font-size:64px;line-height:1}
 .capa h1{letter-spacing:4px;font-size:26px;margin:14px 0 4px}
 .capa p{color:#b9c6dd;font-size:14px;line-height:1.5}
 .capa .num{margin-top:26px;border:1px solid #e8c87255;padding:8px;font-family:monospace;letter-spacing:2px}
 .paginas{flex:1;background:repeating-linear-gradient(#fdf6e3,#fdf6e3 31px,#efe3c2 32px);padding:26px 30px;position:relative}
 .paginas h2{margin:0 0 4px;color:#1d3557;font-size:24px}
 .sub{color:#666;font-size:14px;margin-bottom:14px}
 .carimbos{display:flex;flex-wrap:wrap;gap:16px;margin:18px 0}
 .carimbo{border:3px double #457b9d;color:#1d3557;border-radius:50%;width:118px;height:118px;
   display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;
   transform:rotate(-8deg);font-size:12px;letter-spacing:1px;background:rgba(69,123,157,.06);cursor:pointer}
 .carimbo:nth-child(2){border-color:#e63946;color:#9d1c28;transform:rotate(6deg)}
 .carimbo:nth-child(3){border-color:#2a9d8f;color:#14665c;transform:rotate(-3deg)}
 .carimbo b{font-size:15px}
 .bilhete{background:#fff;border:1px dashed #999;border-left:10px solid #e63946;padding:12px 16px;
   font-family:monospace;font-size:14px;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap}
 table{width:100%;border-collapse:collapse;margin:16px 0;font-size:15px}
 td,th{padding:6px 8px;border-bottom:1px dotted #cbbf9a;text-align:left}
 td.v{text-align:right;font-variant-numeric:tabular-nums}
 .aviso{background:#fff3cd;border-left:5px solid #f4a261;padding:8px 12px;margin:8px 0;font-size:14px}
 form{background:#fffdf4;border:1px solid #d8cfae;padding:16px;margin-top:18px}
 label{display:block;font-size:13px;color:#555;margin:8px 0 2px}
 input,select{width:100%;padding:7px;border:1px solid #bbb;border-radius:4px;font-family:inherit;box-sizing:border-box}
 .grade{display:grid;grid-template-columns:1fr 1fr 1fr;gap:12px}
 button{background:#1d3557;color:#e8c872;border:0;padding:10px 22px;font-family:inherit;font-size:16px;
   letter-spacing:1px;cursor:pointer;border-radius:4px;margin-top:14px}
 #resultado{white-space:pre-wrap;font-family:monospace;font-size:14px;margin-top:12px}
 footer{color:#9aa3b8;text-align:center;font-size:13px;padding:18px}
 @media(max-width:760px){.passaporte{flex-direction:column}.capa{width:auto}}
</style></head><body>
<div class="mesa"><div class="passaporte">
 <div class="capa"><div class="brasao">✈</div><h1>PASSAPORTE</h1>
  <p>ARA 527 · Viagens<br>do voo ao roteiro,<br>guardado na sua máquina</p>
  <div class="num">Nº 5270 · LOCAL</div>
  <p style="margin-top:22px">Sem preços ao vivo, sem nuvem:<br>os custos são os que você digita.</p></div>
 <div class="paginas">
  <h2 id="titulo">Carregando roteiro…</h2>
  <div class="sub" id="sub"></div>
  <div class="carimbos" id="carimbos"></div>
  <div class="bilhete" id="bilhete"></div>
  <table id="orcamento"></table>
  <div id="avisos"></div>
  <form id="form"><b>Carimbar uma viagem nova</b>
   <div class="grade">
    <div><label>De</label><input id="de" value="São Paulo"></div>
    <div><label>Para</label><input id="para" value="Lisboa"></div>
    <div><label>Meio</label><input id="meio" value="voo"></div>
    <div><label>Ida</label><input id="ida" type="date" value="2027-05-01"></div>
    <div><label>Volta</label><input id="volta" type="date" value="2027-05-08"></div>
    <div><label>Custo do trecho (R$)</label><input id="custo" type="number" value="2400"></div>
    <div><label>Hospedagem/noite (R$)</label><input id="noite" type="number" value="200"></div>
    <div><label>Alimentação/dia (R$)</label><input id="comida" type="number" value="60"></div>
    <div><label>Teto (R$)</label><input id="teto" type="number" value="6000"></div>
   </div>
   <button type="submit">Analisar roteiro</button>
   <div id="resultado"></div>
  </form>
 </div>
</div>
<footer>ARA 527 roda só em 127.0.0.1:5270 — nenhum dado sai desta máquina.</footer></div>
<script>
const brl=v=>'R$ '+v.toFixed(2).replace('.',',');
fetch('/api/demo').then(r=>r.json()).then(a=>{
 document.getElementById('titulo').textContent=a.titulo;
 document.getElementById('sub').textContent=a.inicio+' → '+a.fim+' · '+a.dias+' dias · '+a.noites+
   ' noites · '+a.distancia_km.toLocaleString('pt-BR')+' km em linha reta (trechos)';
 document.getElementById('carimbos').innerHTML=a.trechos.map(t=>
  `<div class="carimbo" title="${t.meio}"><span>${t.de.toUpperCase()}</span><b>→ ${t.para.toUpperCase()}</b><span>${t.data}</span><span>${brl(t.custo)}</span></div>`).join('');
 const t=a.trechos[0];
 document.getElementById('bilhete').innerHTML=
  `<span>EMBARQUE ${t.de} → ${t.para}</span><span>${t.data}</span><span>PORTÃO 527</span><span>ASSENTO LOCAL</span>`;
 const rot={transporte:'Transporte',hospedagem:'Hospedagem',atividades:'Atividades',alimentacao:'Alimentação'};
 document.getElementById('orcamento').innerHTML=
  Object.entries(a.categorias).map(([k,v])=>`<tr><td>${rot[k]}</td><td class="v">${brl(v)}</td></tr>`).join('')+
  `<tr><td><b>Total</b> (${brl(a.por_dia)}/dia)</td><td class="v"><b>${brl(a.total)}</b></td></tr>`+
  (a.saldo_teto!==null?`<tr><td>Saldo do teto de ${brl(a.teto)}</td><td class="v">${brl(a.saldo_teto)}</td></tr>`:'');
 document.getElementById('avisos').innerHTML=a.avisos.map(x=>`<div class="aviso">⚠ ${x}</div>`).join('');
});
document.getElementById('form').addEventListener('submit',async e=>{
 e.preventDefault();
 const v=id=>document.getElementById(id).value;
 const roteiro={titulo:v('de')+' → '+v('para'),inicio:v('ida'),fim:v('volta'),
  alimentacao_dia:+v('comida'),teto:+v('teto'),
  trechos:[{data:v('ida'),de:v('de'),para:v('para'),meio:v('meio'),custo:+v('custo')}],
  hospedagens:[{cidade:v('para'),checkin:v('ida'),checkout:v('volta'),custo_noite:+v('noite')}],
  atividades:[]};
 const r=await fetch('/api/analisar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify(roteiro)});
 const a=await r.json();
 document.getElementById('resultado').textContent=r.ok?
  `${a.dias} dias · ${a.noites} noites · ${a.distancia_km} km\\nTotal ${brl(a.total)} (${brl(a.por_dia)}/dia)`+
  (a.avisos.length?'\\n'+a.avisos.join('\\n'):''):
  'Erro: '+(a.erro||r.status);
});
</script></body></html>
"""
