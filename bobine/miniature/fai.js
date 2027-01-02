// Rifà le miniature dei modelli. Serve Playwright. Con un nome in fondo (node miniature/fai.js tokamak) rifà solo quella. Dalla cartella bobine:
//   python3 bobine.py --modelli modelli.html && node miniature/fai.js && python3 bobine.py --modelli modelli.html
const {chromium} = require('playwright'), path = require('path');
(async () => {
  const b = await chromium.launch({args: ['--use-gl=swiftshader', '--enable-unsafe-swiftshader']});
  const p = await b.newPage({viewport: {width: 360, height: 240}, reducedMotion: 'reduce'});
  p.on('pageerror', e => {console.error(e.message); process.exitCode = 1});
  await p.goto('file://' + path.resolve(__dirname, '../modelli.html'));
  await p.addStyleTag({content: 'header,aside,#scala,#tempo,#didascalia,#misure{display:none!important}body{display:block!important}#scena{width:100vw;height:100vh}'});
  for (const id of await p.evaluate(() => MODELLI.map(m => m.id))) {
    if (process.argv[2] && id !== process.argv[2].replaceAll('_', '-')) continue;
    await p.evaluate(id => {location.hash = id}, id);
    await p.waitForFunction(id => attuale && attuale.id === id && attesa.hidden, id, {timeout: 60000});
    await p.evaluate(() => {illumina(.62); gCorrente.visible = false; U.densita.value = D.tokamak ? .04 : .4; sfera.r = {toroide: 1.9, tokamak: 2.75, 'trifase-campo-rotante': 2.4}[attuale.id] || 3; daRifare = true});
    await p.waitForTimeout(1500);
    await p.locator('#tela').screenshot({path: path.join(__dirname, id.replaceAll('-', '_') + '.jpg'), type: 'jpeg', quality: 80});
  }
  await b.close();
})();
