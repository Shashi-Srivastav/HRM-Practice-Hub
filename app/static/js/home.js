{
  const $ = id => document.getElementById(id);
  const starter = $('starter'), quiz = $('quiz'), site = location.origin;
  const kits = {
    pw: `from playwright.sync_api import sync_playwright, expect\n\nwith sync_playwright() as p:\n    page = p.chromium.launch(headless=False).new_page()\n    page.goto("${site}/login")\n    page.get_by_test_id("login-username").fill("admin")\n    page.get_by_test_id("login-password").fill("admin123")\n    page.get_by_test_id("login-submit").click()\n    expect(page.get_by_test_id("page-title")).to_have_text("Employees")`,
    se: `from selenium import webdriver\nfrom selenium.webdriver.common.by import By\nfrom selenium.webdriver.support.ui import WebDriverWait\n\ndriver = webdriver.Chrome()\ndriver.get("${site}/login")\nfor test_id, value in [("login-username", "admin"), ("login-password", "admin123")]:\n    driver.find_element(By.CSS_SELECTOR, f"[data-testid={test_id}]").send_keys(value)\ndriver.find_element(By.CSS_SELECTOR, "[data-testid=login-submit]").click()\nWebDriverWait(driver, 10).until(lambda d: "Employees" in d.page_source)\ndriver.quit()`,
    java: `WebDriver driver = new ChromeDriver();\ndriver.get("${site}/login");\ndriver.findElement(By.cssSelector("[data-testid=login-username]")).sendKeys("admin");\ndriver.findElement(By.cssSelector("[data-testid=login-password]")).sendKeys("admin123");\ndriver.findElement(By.cssSelector("[data-testid=login-submit]")).click();\nnew WebDriverWait(driver, Duration.ofSeconds(10))\n    .until(ExpectedConditions.urlContains("/automation"));\ndriver.quit();`,
    pm: `GET ${site}/api/lab/employees\n\n// Scripts > Post-response\npm.test("Status is 200", () => pm.response.to.have.status(200));\npm.test("Has data", () => pm.expect(pm.response.json().data).to.be.an("array"));`
  };
  const pick = key => {
    starter.querySelector('pre').textContent = kits[key];
    starter.querySelectorAll('[data-kit]').forEach(b => b.setAttribute('aria-pressed', b.dataset.kit === key));
  };
  starter.addEventListener('click', e => {
    if (e.target.dataset.kit) pick(e.target.dataset.kit);
    if (e.target.classList.contains('copy')) navigator.clipboard.writeText(starter.querySelector('pre').textContent).then(() => e.target.textContent = 'Copied');
  });
  pick('pw');

  const questions = [ // [question, options, correct index, reason]
    ['Which status code means a record was created?', ['200', '201', '204'], 1, '201 Created.'],
    ['What is the best way to wait for a button?', ['A fixed sleep', 'An expectation that waits', 'Reload until it shows'], 1, 'It waits only as long as needed.'],
    ['Which request changes only one field?', ['PUT', 'PATCH', 'GET'], 1, 'PATCH sends just what changes.'],
    ['What does a page object hold?', ['Screen actions', 'Test results', 'Passwords'], 0, 'Actions live there, checks stay in tests.'],
    ['No token is sent to a protected API. Expect?', ['404', '500', '401'], 2, '401 Unauthorized.']];
  let n = 0, score = 0;
  const ask = () => {
    const [text, options] = questions[n];
    $('q-count').textContent = `Question ${n + 1} of ${questions.length}`;
    $('q-text').textContent = text;
    $('q-note').textContent = '';
    $('q-next').hidden = true;
    $('q-options').replaceChildren(...options.map((o, i) => Object.assign(document.createElement('button'), { type: 'button', textContent: o, onclick: () => answer(i) })));
  };
  const answer = i => {
    const [, , right, why] = questions[n];
    if (i === right) score++;
    [...$('q-options').children].forEach((b, k) => { b.disabled = true; if (k === right) b.setAttribute('aria-pressed', 'true'); });
    $('q-note').textContent = `${i === right ? 'Correct.' : 'Not quite.'} ${why}`;
    $('q-next').hidden = false;
    $('q-next').textContent = n === questions.length - 1 ? 'See score' : 'Next';
  };
  $('q-next').onclick = () => {
    if (++n < questions.length) return ask();
    if (n > questions.length) { n = score = 0; return ask(); }
    $('q-text').textContent = `You scored ${score} of ${questions.length}`;
    $('q-count').textContent = $('q-note').textContent = '';
    $('q-options').replaceChildren();
    $('q-next').textContent = 'Try again';
  };
  ask();

  fetch('/quality/data').then(r => r.json()).then(d => {
    const tests = suite => d.catalog.filter(s => s.suite === suite).reduce((n, s) => n + s.tests.length, 0);
    const values = { employees: Object.values(d.live.departments).reduce((a, b) => a + b, 0), ui: tests('ui'), api: tests('api'), routes: d.coverage.api.length };
    document.querySelectorAll('[data-stat]').forEach(el => el.textContent = values[el.dataset.stat]);
  }).catch(() => {});
}
