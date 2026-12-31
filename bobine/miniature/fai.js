// Rifà le miniature dei modelli. Serve Playwright. Dalla cartella bobine:
//   python3 bobine.py --modelli modelli.html && node miniature/fai.js && python3 bobine.py --modelli modelli.html
const {chromium} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport: {width: 730, height: 240}, reducedMotion: 'reduce'});   // 360 px di scena
  p.on('pageerror', e => {console.error(e.message); process.exitCode = 1});
  await p.goto('file://' + path.resolve(__dirname, '../modelli.html'));
  await p.addStyleTag({content: '#scala,#tempo,#didascalia{display:none!important}@media(max-width:760px){body{flex-direction:row!important}#scena{flex:1!important}aside{width:370px!important;flex:none!important}}'});
  for (const id of await p.evaluate(() => MODELLI.map(m => m.id))) {
    await p.evaluate(id => {location.hash = id}, id);
    await p.waitForFunction(id => attuale && attuale.id === id && attesa.hidden, id, {timeout: 60000});
    await p.evaluate(() => {sfera.r = {toroide: 1.9, 'trifase-campo-rotante': 2.4}[attuale.id] || 3; daRifare = true});
    await p.waitForTimeout(1500);
    await p.locator('#tela').screenshot({path: path.join(__dirname, id.replaceAll('-', '_') + '.jpg'), type: 'jpeg', quality: 80});
  }
  await b.close();
})();
