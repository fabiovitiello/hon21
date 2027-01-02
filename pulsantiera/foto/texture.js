const {chromium}=require('playwright'),fs=require('fs');const S=process.env.LAVORO+'/';(async()=>{const b=await chromium.launch();
await Promise.all(['F.Cu','F.Mask','F.SilkS','B.Cu','B.Mask'].map(async l=>{const p=await b.newPage({viewport:{width:4800,height:2820}});let s=fs.readFileSync(S+'L'+l+'.svg','utf8');s=s.slice(s.indexOf('<svg'));
s=s.replace(/viewBox="[^"]*"/,'viewBox="0.0481 0.0408 160 94" preserveAspectRatio="none"');
await p.setContent('<style>body{margin:0;background:#fff}svg{width:4800px;height:2820px}</style>'+s);await p.screenshot({path:S+'ren/'+l+'.png'})}));await b.close()})()
