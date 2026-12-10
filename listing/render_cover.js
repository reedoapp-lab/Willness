const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch({ executablePath: '/opt/pw-browsers/chromium', args: ['--no-sandbox','--allow-file-access-from-files'] });
  const p = await b.newPage({ viewport: { width: 1280, height: 720 }, deviceScaleFactor: 1 });
  await p.goto('file:///home/user/willness/listing/cover.html');
  await p.waitForTimeout(500);
  await p.screenshot({ path: '/home/user/willness/listing/cover-1280x720.png' });
  await b.close();
})();
