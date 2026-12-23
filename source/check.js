// The page's own formulas against the code of the projects (figures/check.json), and the page in use: node check.js <screens folder>
const { chromium } = require("playwright"), fs = require("fs"), path = require("path");
(async () => {
  const known = JSON.parse(fs.readFileSync(path.join(__dirname, "figures/check.json"), "utf8"));
  const html = fs.readFileSync(path.join(__dirname, "../index.html"), "utf8");
  const take = (from, to) => html.slice(html.indexOf(from), html.indexOf(to));
  const { newton, branin, descend, designs } = new Function(take("const newton =", "const curve =") + take("const branin =", "const map =") + "return { newton, branin, descend, designs };")();
  let worst = 0;
  for (const [x0, iterates] of Object.entries(known.newton)) newton(+x0).forEach((x, n) => { worst = Math.max(worst, Math.abs(x - iterates[n])); });
  console.log("Newton, largest difference", worst);
  // designs are written with four decimals
  console.log("Branin, largest difference", Math.max(...designs.map((q, i) => Math.abs(branin(...q) - known.branin[i]))));
  console.log("descents end above the minimum by", Math.max(...designs.map((q) => branin(...descend(...q).at(-1)) - 5 / (4 * Math.PI))));
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1440, height: 900 }, locale: "pt-BR" });
  page.on("pageerror", (error) => console.log("ERROR", error.message));
  await page.goto("file://" + path.join(__dirname, "../index.html")); await page.waitForTimeout(2200);
  const state = () => page.evaluate(() => [document.querySelector(".tangent").getAttribute("d"), document.querySelector(".mesh").getAttribute("d"), document.querySelector(".descent").getAttribute("d")].map((d) => d.length + d.slice(0, 40)));
  const rest = await state();
  const at = async (name, x, y) => { const b = await page.locator(name).boundingBox(); await page.mouse.move(b.x + b.width * x, b.y + b.height * y); await page.waitForTimeout(900); return state(); };
  const a = await at(".numerical .drawing", 0.9, 0.8); await page.screenshot({ path: process.argv[2] + "/n.png" });
  const b = await at(".cae .drawing", 0.5, 0.25); await page.screenshot({ path: process.argv[2] + "/c.png" });
  const c = await at(".statistical .drawing", 0.85, 0.6); await page.screenshot({ path: process.argv[2] + "/s.png" });
  console.log("each drawing follows", a[0] !== rest[0], b[1] !== rest[1], c[2] !== rest[2]);
  await page.mouse.move(5, 5); await page.waitForTimeout(1500);
  console.log("each one stays as the hand left it", (await state()).every((v, i) => v === c[i]));
  await browser.close();
})();
